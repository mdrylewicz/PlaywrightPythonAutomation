import allure
import pytest
from playwright.sync_api import expect

from shadymeadows.methods.home_methods import HomeMethods
from shadymeadows.methods.room_api import RoomApi
from shadymeadows.methods.testdata import MOCK_ROOM
from utility.allure_utils import attach_json


@allure.feature("Rooms")
class TestRooms:
    @pytest.mark.smoke
    @allure.tag("api-to-ui")
    def test_every_room_from_the_api_is_shown_on_the_home_page(self, room_api: RoomApi, home: HomeMethods) -> None:
        assert len(room_api.get_rooms()) > 0, "public room API returned no rooms"

        rooms = home.open_and_capture_rooms()
        attach_json("Rooms served to the home page", rooms)
        assert len(rooms) > 0

        expect(home.locators.room_cards).to_have_count(len(rooms))
        for room in rooms:
            card = home.locators.room_card(room["type"])
            expect(card).to_be_visible()
            expect(home.locators.room_price(card)).to_contain_text(f"£{room['roomPrice']}")
            for feature in room["features"]:
                expect(card).to_contain_text(feature)

    @allure.tag("mocked")
    def test_shows_the_rooms_the_api_serves_mocked_response(self, home: HomeMethods) -> None:
        home.mock_rooms([MOCK_ROOM])
        home.open()

        expect(home.locators.room_cards).to_have_count(1)
        card = home.locators.room_card(MOCK_ROOM["type"])
        expect(card).to_contain_text(MOCK_ROOM["description"])
        expect(home.locators.room_price(card)).to_contain_text(f"£{MOCK_ROOM['roomPrice']}")
        for feature in MOCK_ROOM["features"]:
            expect(card).to_contain_text(feature)

    @allure.tag("mocked")
    def test_shows_no_room_cards_when_the_api_returns_none_mocked_response(self, home: HomeMethods) -> None:
        home.mock_rooms([])
        home.open()

        expect(home.locators.rooms_section).to_be_visible()
        expect(home.locators.room_cards).to_have_count(0)
