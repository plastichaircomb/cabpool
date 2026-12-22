from .queue import waiting_queue

def pick_passengers(cab):
    return list(waiting_queue(cab.destination_id, cab.date, cab.slot)[: cab.seats])