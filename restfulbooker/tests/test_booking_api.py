"""Read-only API tests against the public Restful Booker API.

They don't create or change data, so they're safe to run against a shared environment.
"""

import re
from typing import cast

import allure
import pytest

from restfulbooker.methods.booking_api import Booking, BookingApi
from utility.allure_utils import attach_json

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def first_booking_id(booking_api: BookingApi) -> int:
    ids = booking_api.get_booking_ids().json()
    return cast(int, ids[0]["bookingid"])


@allure.feature("Bookings")
class TestBookingApi:
    @pytest.mark.smoke
    def test_health_check_responds(self, booking_api: BookingApi) -> None:
        response = booking_api.ping()
        assert response.status == 201

    @pytest.mark.smoke
    def test_lists_booking_ids(self, booking_api: BookingApi) -> None:
        response = booking_api.get_booking_ids()
        assert response.ok
        assert "application/json" in response.headers["content-type"]

        ids = response.json()
        assert len(ids) > 0
        for item in ids:
            assert set(item) == {"bookingid"}
            assert isinstance(item["bookingid"], int)

    def test_a_booking_has_the_documented_shape(self, booking_api: BookingApi) -> None:
        booking_id = first_booking_id(booking_api)

        response = booking_api.get_booking(booking_id)
        assert response.status == 200
        booking = cast(Booking, response.json())
        attach_json(f"Booking {booking_id}", booking)

        assert isinstance(booking["firstname"], str)
        assert isinstance(booking["lastname"], str)
        assert isinstance(booking["totalprice"], (int, float))
        assert isinstance(booking["depositpaid"], bool)
        assert ISO_DATE.match(booking["bookingdates"]["checkin"])
        assert ISO_DATE.match(booking["bookingdates"]["checkout"])

    def test_filtering_by_name_returns_the_matching_booking(self, booking_api: BookingApi) -> None:
        booking_id = first_booking_id(booking_api)
        booking = cast(Booking, booking_api.get_booking(booking_id).json())

        response = booking_api.get_booking_ids({"firstname": booking["firstname"], "lastname": booking["lastname"]})
        assert response.ok
        assert {"bookingid": booking_id} in response.json()

    def test_an_unknown_booking_returns_404(self, booking_api: BookingApi) -> None:
        response = booking_api.get_booking(999_999_999)
        assert response.status == 404
