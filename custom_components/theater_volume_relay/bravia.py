"""Two Sony Bravia REST calls; no Home Assistant imports so it can be tested alone."""

from aiohttp import ClientSession, ClientTimeout


class BraviaError(Exception):
    """The TV rejected a request."""


class BraviaAuthError(BraviaError):
    """The Pre-Shared Key was refused."""


class Bravia:
    def __init__(self, session: ClientSession, host: str, psk: str) -> None:
        self._session = session
        self._base = f"http://{host}/sony"
        self._headers = {"X-Auth-PSK": psk}

    async def _call(self, service: str, method: str, params: list) -> list:
        body = {"method": method, "params": params, "id": 1, "version": "1.0"}
        async with self._session.post(
            f"{self._base}/{service}",
            json=body,
            headers=self._headers,
            timeout=ClientTimeout(total=2),
        ) as resp:
            if resp.status in (401, 403):
                raise BraviaAuthError(method)
            data = await resp.json(content_type=None)
        if "error" in data:
            if data["error"][0] in (401, 403):
                raise BraviaAuthError(method)
            raise BraviaError(f"{method}: {data['error']}")
        return data.get("result", [])

    async def speaker_volume(self) -> int | None:
        result = await self._call("audio", "getVolumeInformation", [])
        for item in result[0] if result else []:
            if item.get("target") == "speaker":
                return item["volume"]
        return None

    async def set_speaker_volume(self, volume: int) -> None:
        await self._call(
            "audio", "setAudioVolume", [{"target": "speaker", "volume": str(volume)}]
        )

    async def check_key(self) -> None:
        """An authenticated read; state errors (TV asleep) still prove the key."""
        try:
            await self._call("avContent", "getPlayingContentInfo", [])
        except BraviaAuthError:
            raise
        except BraviaError:
            pass
