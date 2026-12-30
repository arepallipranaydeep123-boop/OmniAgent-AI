from uuid import uuid4

from datetime import datetime

from movies.bookmyshow import BookMyShowAdapter


def prepare_booking(show):

    return {
        "booking_id": str(uuid4()),

        "platform": "bookmyshow",

        "movie": show["movie"],

        "city": show["city"],

        "theatre": show["theatre"],

        "language": show["language"],

        "format": show["format"],

        "show_date": show["show_date"],

        "show_time": show["show_time"],

        "tickets": show["tickets"],

        "ticket_price": show["ticket_price"],

        "subtotal": show["subtotal"],

        "booking_fee": show["total_booking_fee"],

        "estimated_total": show["estimated_total"],

        "created_at": datetime.now().isoformat(),

        "data_source": "sample_movies",

        "status": "awaiting_confirmation",

        "booking_completed": False
    }


def confirm_booking(draft, approved=False):

    if not approved:

        return {
            **draft,
            "status": "cancelled",
            "booking_completed": False
        }

    if draft["status"] != "awaiting_confirmation":

        return {
            **draft,
            "status": "invalid_draft",
            "booking_completed": False
        }

    adapter = BookMyShowAdapter()

    result = adapter.open_app()

    return {
        **draft,

        "status": (
            "app_launch_requested"
            if result.get("status") == "launch_requested"
            else "app_launch_failed"
        ),

        "launch_result": result,

        "booking_completed": False,

        "message": (
            "Verify the real movie, theatre, "
            "showtime, seats and final price "
            "inside BookMyShow."
        )
    }

