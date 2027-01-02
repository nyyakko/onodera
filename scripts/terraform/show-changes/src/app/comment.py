import pathlib

import libjson.parser


def find_comment_from_bot_containing_text(
    comments: libjson.parser.JsonObject, text: str
) -> libjson.parser.JsonObject | None:
    for comment in libjson.parser.get(comments, list) or []:
        comment_user = libjson.parser.get(comment, dict, "user") or {}
        if libjson.parser.get(comment_user, str, "type") != "Bot":
            continue
        if text not in (libjson.parser.get(comment, str, "body") or ""):
            continue
        return libjson.parser.get(comment, dict)
    return None
