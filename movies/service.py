from datetime import time

from movies.models import MovieRequest

from movies.bookmyshow import BookMyShowAdapter


adapter = BookMyShowAdapter()


def search_movies(request):

    request = MovieRequest.model_validate(
        request
    )

    shows = adapter.search_movies(
        request.city
    )

    results = []

    for show in shows:

        # Movie filtering
        if request.movie:

            if (
                request.movie.lower()
                not in show["movie"].lower()
            ):

                continue

        # Language filtering
        if request.language:

            if (
                request.language.lower()
                != show["language"].lower()
            ):

                continue

        # Theatre filtering
        if request.theatre:

            if (
                request.theatre.lower()
                not in show["theatre"].lower()
            ):

                continue

        # Date filtering
        if (
            show["show_date"]
            != request.show_date.isoformat()
        ):

            continue

        show_time = time.fromisoformat(
            show["show_time"]
        )

        # Starting time filtering
        if request.after_time:

            if show_time < request.after_time:

                continue

        # Ending time filtering
        if request.before_time:

            if show_time > request.before_time:

                continue

        # Sample seat availability
        if (
            show["available_seats"]
            < request.tickets
        ):

            continue

        # Calculate ticket price
        subtotal = (
            show["ticket_price"]
            * request.tickets
        )

        total_fee = (
            show["booking_fee"]
            * request.tickets
        )

        total = round(
            subtotal + total_fee,
            2
        )

        # Budget filtering
        if request.budget is not None:

            if total > request.budget:

                continue

        results.append({
            **show,
            "tickets": request.tickets,
            "subtotal": subtotal,
            "total_booking_fee": total_fee,
            "estimated_total": total,
            "data_source": "sample_movies"
        })

    # Sorting
    if request.sort_by == "rating":

        results.sort(
            key=lambda x: (
                -x["rating"],
                x["estimated_total"]
            )
        )

    elif request.sort_by == "time":

        results.sort(
            key=lambda x: x["show_time"]
        )

    else:

        results.sort(
            key=lambda x: x["estimated_total"]
        )

    return results