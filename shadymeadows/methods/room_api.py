from typing import TypedDict, cast

from playwright.sync_api import APIRequestContext

from utility.step import step


class Room(TypedDict):
    roomid: int
    roomName: str
    type: str
    accessible: bool
    roomPrice: int
    features: list[str]
    description: str
    image: str


class RoomApi:
    """Public, read-only room endpoint of the Restful Booker Platform."""

    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    @step("GET /api/room")
    def get_rooms(self) -> list[Room]:
        response = self.request.get("/api/room")
        if not response.ok:
            raise AssertionError(f"GET /api/room failed: {response.status} {response.text()}")
        return cast(list[Room], response.json()["rooms"])
