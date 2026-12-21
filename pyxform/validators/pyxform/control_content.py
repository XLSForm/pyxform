"""Validations for label/hint/media."""

from collections.abc import Mapping

from pyxform import constants as co
from pyxform.errors import ErrorCode, PyXFormError
from pyxform.question_type_dictionary import QUESTION_TYPE_HAS_CONTROL
from pyxform.utils import coalesce


def validate_big_image(
    row: dict,
    row_num: int,
    sheet_name: str,
    *,
    default_language: str = co.DEFAULT_LANGUAGE_VALUE,
) -> bool:
    """Each big image needs a thumbnail on the same row in the same language."""
    media = row.get(co.MEDIA)
    if not isinstance(media, Mapping) or not (big_image := media.get("big-image")):
        return True

    image = media.get("image")
    if not image and isinstance(big_image, str):
        raise PyXFormError(
            code=ErrorCode.LABEL_002, context={"row": row_num, "sheet": sheet_name}
        )

    def languages(value) -> set[str]:
        if isinstance(value, Mapping):
            return {lang for lang, filename in value.items() if filename}
        # Media without a language suffix is emitted only in the form's default.
        return {default_language} if value else set()

    if missing := languages(big_image) - languages(image):
        raise PyXFormError(
            code=ErrorCode.LABEL_004,
            context={
                "row": row_num,
                "sheet": sheet_name,
                "languages": ", ".join(f"'{lang}'" for lang in sorted(missing)),
            },
        )
    return True


def question_must_have_visible_control(row: Mapping) -> bool:
    """
    Determine whether the question definition must have a label/hint/media.

    Or in other words, would this question need to have a user-visible form control.
    """
    return (
        # Has a default control tag.
        row.get(co.TYPE) in QUESTION_TYPE_HAS_CONTROL
        # Has a calculation that sets the value.
        and not coalesce(row.get(co.BIND), {}).get(co.CALCULATE)
        # Has a trigger that clears (or sets) the value.
        and not row.get(co.TRIGGER)
        # Is a row header for a field-list group grid.
        and not coalesce(row.get(co.CONTROL), {}).get(co.APPEARANCE)
        == co.APPEARANCE_LABEL
    )


def question_has_control_content(row: Mapping) -> bool:
    return bool(row.get(co.LABEL) or row.get(co.HINT) or row.get(co.MEDIA))


def question_has_visible_control(row: Mapping) -> bool:
    """Determine whether the question definition will have a user-visible control."""
    return bool(
        # Has a default control tag.
        row.get(co.TYPE) in QUESTION_TYPE_HAS_CONTROL
        and (
            # Has label/hint/media to put in the control tag.
            question_has_control_content(row=row)
            # Is a row header for a field-list group grid.
            or coalesce(row.get(co.CONTROL), {}).get(co.APPEARANCE) == co.APPEARANCE_LABEL
        )
    )


def validate_control_content(row: dict, row_num: int) -> bool:
    """Check if a question has user-visible control content."""
    if question_must_have_visible_control(row=row) and not question_has_control_content(
        row=row
    ):
        raise PyXFormError(code=ErrorCode.LABEL_003, context={"row": row_num})
    else:
        return True
