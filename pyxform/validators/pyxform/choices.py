from pyxform import constants as co
from pyxform.errors import ErrorCode, PyXFormError
from pyxform.parsing.variable_reference import has_pyxform_reference
from pyxform.validators.pyxform import control_content as ccv


def validate_headers(
    headers: tuple[tuple[str, ...], ...], warnings: list[str]
) -> tuple[str, ...]:
    def check():
        for header in headers:
            header = header[0]
            if header != co.LIST_NAME_S and (" " in header or header == ""):
                warnings.append(ErrorCode.HEADER_004.value.format(column=header))
                yield header

    return tuple(check())


def validate_choice_list(
    options: list[dict],
    allow_duplicates: bool = False,
    *,
    default_language: str = co.DEFAULT_LANGUAGE_VALUE,
) -> None:
    seen_options = set()
    duplicate_error_rows = []
    for option in options:
        name = option.get(co.NAME)
        if name is None:
            raise PyXFormError(code=ErrorCode.NAMES_006, context={"row": option["__row"]})
        elif has_pyxform_reference(value=name):
            raise PyXFormError(code=ErrorCode.NAMES_018, context={"row": option["__row"]})
        elif co.LABEL not in option and co.MEDIA not in option:
            raise PyXFormError(code=ErrorCode.LABEL_001, context={"row": option["__row"]})

        ccv.validate_big_image(
            row=option,
            row_num=option["__row"],
            sheet_name=co.CHOICES,
            default_language=default_language,
        )

        if not allow_duplicates:
            if name in seen_options:
                duplicate_error_rows.append(str(option["__row"]))
            else:
                seen_options.add(name)

    if len(duplicate_error_rows) == 1:
        raise PyXFormError(
            code=ErrorCode.NAMES_007,
            context={"row": duplicate_error_rows[0]},
        )
    elif len(duplicate_error_rows) > 1:
        raise PyXFormError(
            code=ErrorCode.NAMES_017,
            context={
                "row": duplicate_error_rows[0],
                "other_rows": ", ".join(duplicate_error_rows[1:]),
            },
        )


def validate_and_clean_choices(
    choices: dict[str, list[dict]],
    warnings: list[str],
    headers: tuple[tuple[str, ...], ...],
    allow_duplicates: bool = False,
    *,
    default_language: str = co.DEFAULT_LANGUAGE_VALUE,
) -> dict[str, list[dict]]:
    """
    Warn about invalid or duplicate choices, and remove choices with invalid headers.

    Choices columns are output as XML elements so they must be valid XML tags.

    :param choices: Choices data from the XLSForm.
    :param warnings: Warnings list.
    :param headers: choices data headers i.e. unique dict keys.
    :param default_language: Language used for unqualified media columns.
    :param allow_duplicates: If True, duplicate choice names are allowed in the XLSForm.
    """
    invalid_headers = validate_headers(headers, warnings)
    for options in choices.values():
        validate_choice_list(
            options=options,
            default_language=default_language,
            allow_duplicates=allow_duplicates,
        )
        for option in options:
            for invalid_header in invalid_headers:
                option.pop(invalid_header, None)
            option.pop("__row", None)
    return choices
