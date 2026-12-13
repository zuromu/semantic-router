"""Router-managed vector-store inspection."""

from __future__ import annotations

from cli.router_management_client import RouterManagementClient
from cli.terminal import echo, fields, heading

VECTOR_STORES_PATH = "/api/v1/storage/vector-stores"
VECTOR_STORES_PAGE_SIZE = 100


def list_vector_stores(
    endpoint: str | None = None,
    timeout: int = 15,
    token_env: str = "VSR_MGMT_TOKEN",
) -> None:
    """List vector stores through the canonical Router management API."""

    client = RouterManagementClient(endpoint, timeout=timeout, token_env=token_env)
    stores = _fetch_vector_stores(client)

    heading(f"Vector stores ({len(stores)})")
    fields((("Endpoint", client.base_url + VECTOR_STORES_PATH),))
    echo()
    _print_vector_stores(stores)


def _fetch_vector_stores(client: RouterManagementClient) -> list:
    """Read every page of the vector-store list."""

    stores: list = []
    after = ""
    while True:
        params = {"limit": str(VECTOR_STORES_PAGE_SIZE)}
        if after:
            params["after"] = after
        data = client.request("GET", VECTOR_STORES_PATH, params=params).payload
        page = data.get("data") if isinstance(data, dict) else None
        if not isinstance(page, list) or not page:
            return stores
        stores.extend(page)
        last = page[-1]
        last_id = str(last.get("id") or "") if isinstance(last, dict) else ""
        if len(page) < VECTOR_STORES_PAGE_SIZE or not last_id or last_id == after:
            return stores
        after = last_id


def _print_vector_stores(stores: list) -> None:
    if not stores:
        echo("No vector stores have been created.")
        return

    for index, store in enumerate(stores):
        if not isinstance(store, dict):
            continue
        if index:
            echo()
        name = str(store.get("name") or "(unnamed)")
        store_id = str(store.get("id") or "-")
        heading(name)
        details: list[tuple[str, object]] = [("ID", store_id)]
        status = store.get("status")
        if status:
            details.append(("Status", status))

        backend = store.get("backend_type")
        if backend:
            details.append(("Backend", backend))

        counts = store.get("file_counts")
        if isinstance(counts, dict):
            total = counts.get("total", 0)
            completed = counts.get("completed", 0)
            in_progress = counts.get("in_progress", 0)
            failed = counts.get("failed", 0)
            details.append(
                (
                    "Files",
                    f"{total} total ({completed} completed, "
                    f"{in_progress} in progress, {failed} failed)",
                )
            )
        fields(details)
