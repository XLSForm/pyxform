import re

from pyxform import constants as co
from pyxform.aliases import yes_no
from pyxform.errors import ErrorCode, PyXFormError
from pyxform.parsing.expression import is_xml_tag

# setting name, default value.
BOOL_SETTINGS = {
    "add_none_option": "no",
    "clean_text_values": "yes",
    co.ALLOW_CHOICE_DUPLICATES: "no",
    co.AUTO_DELETE: "no",
    co.AUTO_SEND: "no",
    co.CLIENT_EDITABLE: "no",
}


def resolve_bool_settings(settings: dict, warnings: list[str]) -> None:
    """
    Update the settings data with resolved values for bool settings.

    :param settings: The settings data.
    :param warnings: If a value did not resolve, the default value is used with a warning.
    """
    for name, default in BOOL_SETTINGS.items():
        if name in settings:
            value = settings[name]
            resolved = yes_no.get(value, None)
            if resolved is None:
                warnings.append(
                    ErrorCode.SETTING_001.value.format(
                        name=name, value=value, default=default
                    ),
                )
                resolved = yes_no.get(default, False)
            settings[name] = resolved


# Settings whose values are plain text and may be displayed without rich-text styling.
# instance_name is an XPath expression, so scanning its raw source would mistake
# markup-like text inside XPath string literals for formatting in the displayed value.
STYLING_SETTINGS = {
    co.TITLE: "form_title",
    co.ID_STRING: "form_id",
    co.VERSION: "version",
}

# Deliberately limited to common Markdown bold and HTML formatting tags. Avoid
# matching arbitrary angle-bracket text or XPath expressions.
UNSUPPORTED_STYLING_PATTERN = re.compile(
    r"\*\*|<\s*/?\s*(?:br|b|strong|i|em|u|p|div)\b[^>]*>",
    re.IGNORECASE,
)


def warn_unsupported_styling(settings: dict, warnings: list[str]) -> None:
    """Warn when plain-text settings contain markup ODK clients do not style.

    The instance_name setting is intentionally excluded because it contains an
    XPath expression. Markup-like text inside XPath string literals may be
    intentional output, and inspecting the raw expression would create false positives.
    """
    for setting, display_name in STYLING_SETTINGS.items():
        value = settings.get(setting)
        if isinstance(value, str) and UNSUPPORTED_STYLING_PATTERN.search(value):
            warnings.append(
                ErrorCode.SETTING_002.value.format(name=display_name)
            )


def validate_name(name: str | None, from_sheet: bool = True):
    """
    The name must be a valid XML Name since it is used for the primary instance element.

    :param name: The value to check.
    :param from_sheet: If True, the value is from the settings sheet (rather than the
      file name or form_name API usage), so the sheet name should be included in the
      error (if any).
    """
    if name is not None and not is_xml_tag(value=name):
        if from_sheet:
            raise PyXFormError(
                code=ErrorCode.NAMES_008,
                context={"sheet": co.SETTINGS, "row": 1, "column": co.NAME},
            )
        else:
            raise PyXFormError(code=ErrorCode.NAMES_009, context={"name": "form_name"})
