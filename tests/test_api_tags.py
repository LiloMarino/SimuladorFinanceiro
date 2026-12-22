"""A referência da API agrupa cada rota pela tag e cada tag pelo bloco."""

from backend.routes.tags import ApiBlock, ApiTag
from main import create_api

METHODS = {"get", "post", "put", "patch", "delete"}


def test_every_route_has_one_tag_from_the_enum() -> None:
    schema = create_api().openapi()
    valid = {tag.value for tag in ApiTag}
    untagged = [
        f"{method.upper()} {path}"
        for path, operations in schema["paths"].items()
        for method, operation in operations.items()
        if method in METHODS
        and not (
            len(operation.get("tags", [])) == 1 and set(operation["tags"]) <= valid
        )
    ]
    assert untagged == []


def test_every_block_is_in_the_tag_groups() -> None:
    schema = create_api().openapi()
    groups = {group["name"]: group["tags"] for group in schema["x-tagGroups"]}
    assert list(groups) == [block.value for block in ApiBlock]
    assert [tag for tags in groups.values() for tag in tags] == [
        tag["name"] for tag in schema["tags"]
    ]
