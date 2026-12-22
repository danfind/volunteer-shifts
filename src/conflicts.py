from datetime import timedelta

GAP = timedelta(minutes=15)


def find_conflict(start, end, existing):
    """existing: iterable of (shift_id, start, end). No writes."""
    for old_id, old_start, old_end in existing:
        if start < old_end + GAP and old_start < end + GAP:
            pause = max(start - old_end, old_start - end)
            return old_id, pause
    return None
