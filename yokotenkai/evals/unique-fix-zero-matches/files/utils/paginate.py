def total_pages(total, page_size):
    """Number of pages needed to show `total` rows, `page_size` per page."""
    if total == 0:
        return 0
    return total // page_size + 1


def page_slice(rows, page, page_size):
    start = (page - 1) * page_size
    return rows[start:start + page_size]
