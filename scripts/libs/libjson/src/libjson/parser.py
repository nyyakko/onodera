import collections
import json
import pathlib
import typing

type JsonPrimitive = str | int | float | bool | None
type JsonValue = (
    JsonPrimitive
    | collections.abc.Sequence["JsonValue"]
    | collections.abc.Mapping[str | int, "JsonValue"]
)
type JsonObject = collections.abc.Mapping[str | int, JsonValue] | collections.abc.Sequence["JsonObject"]

P = typing.TypeVar("P", str, int, float, bool)


def parse_json_from_file(path: pathlib.Path) -> JsonObject:
    with pathlib.Path(path).open() as file:
        return json.load(file)


def parse_json_from_text(text: str) -> JsonObject:
    return json.loads(text)


@typing.overload
def get[P: (str, int, float, bool)](
    data: JsonValue, type_: type[P], *path: str | int
) -> P | None: ...


@typing.overload
def get(
    data: JsonValue, type_: type[list[JsonValue]], *path: str | int
) -> collections.abc.Sequence[JsonValue] | None: ...


@typing.overload
def get(
    data: JsonValue, type_: type[dict[str | int, JsonValue]], *path: str | int
) -> JsonObject | None: ...


def get(data: JsonValue, type_: type[object], *path: str | int) -> JsonValue:
    for key in path:
        if isinstance(data, collections.abc.Mapping):
            data = data.get(key)
        elif (
            isinstance(data, collections.abc.Sequence)
            and not isinstance(data, str)
            and isinstance(key, int)
        ):
            data = data[key] if -len(data) <= key < len(data) else None
        else:
            return None
    return data if isinstance(data, type_) else None
