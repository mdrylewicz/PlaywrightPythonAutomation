from typing import NotRequired, TypedDict, cast

from playwright.sync_api import APIRequestContext, APIResponse

from utility.step import step


class BookingDates(TypedDict):
    checkin: str
    checkout: str


class Booking(TypedDict):
    firstname: str
    lastname: str
    totalprice: int
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: NotRequired[str]


class BookingFilter(TypedDict, total=False):
    firstname: str
    lastname: str
    checkin: str
    checkout: str


class BookingApi:
    """Client for https://restful-booker.herokuapp.com (API docs: /apidoc).

    Methods return the raw APIResponse so tests can assert on status codes as well as bodies.
    """

    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    @step("GET /ping")
    def ping(self) -> APIResponse:
        return self.request.get("/ping")

    @step("GET /booking {filter}")
    def get_booking_ids(self, filter: BookingFilter | None = None) -> APIResponse:
        return self.request.get("/booking", params=cast(dict[str, str | float | bool], filter or {}))

    @step("GET /booking/{booking_id}")
    def get_booking(self, booking_id: int) -> APIResponse:
        return self.request.get(f"/booking/{booking_id}")
