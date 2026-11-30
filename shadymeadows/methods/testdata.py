from shadymeadows.methods.room_api import Room

# A room that doesn't exist on the real site, used with HomeMethods.mock_rooms().
MOCK_ROOM: Room = {
    "roomid": 9001,
    "roomName": "901",
    "type": "Penthouse",
    "accessible": True,
    "roomPrice": 999,
    "features": ["WiFi", "Views"],
    "description": "Mocked room served by Playwright route interception.",
    "image": "/images/room1.jpg",
}
