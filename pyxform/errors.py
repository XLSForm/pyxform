"""Common base classes for pyxform exceptions."""

from enum import Enum
from string import Formatter
from typing import Any


class _ErrorFormatter(Formatter):
    """Allows specifying a default for missing format keys."""

    def __init__(self, default_value: str = "unknown"):
        self.default_value: str = default_value

    def get_value(self, key, args, kwargs):
        if isinstance(key, str):
            value = kwargs.get(key, None)
            if value is None:
                return self.default_value
            else:
                return value
        else:
            return super().get_value(key, args, kwargs)


_ERROR_FORMATTER = _ErrorFormatter()


class Detail:
    """ErrorCode details."""

    __slots__ = ("field_names", "msg", "name")

    def __init__(self, name: str, msg: str) -> None:
        """
        :param name: A brief description of the error, used for organising messages and/or
          technical words that are not suitable for the user-visible message.
        :param msg: The message shown to the user. May include string formatting {tokens}
          which are resolved from context data made available to the PyXFormError.
        """
        self.name: str = name
        self.msg: str = msg
        self.field_names: tuple[str, ...] = tuple(
            field_name
            for _, field_name, _, _ in _ERROR_FORMATTER.parse(msg)
            if field_name is not None
        )

    def format(self, **kwargs):
        return _ERROR_FORMATTER.format(self.msg, **kwargs)


class ErrorCode(Enum):
    """
    A collection of error messages used in pyxform.

    The enum names only have to be unique, but for organisation purposes, try to use a
    prefix word that aligns to the topic of the message. The number suffix is not
    significant and does not have to be sequential. With reference to the SQLSTATE standard
    as an example, the enum name would be the sqlstate code, and the Detail.name would be
    the "class text" and the Detail.msg would be the "subclass text" (with app context).

    When writing error messages, try to follow a consistent structure (in the order shown
    below) to help users quickly understand the message and resolve problems:

    - error location: where is the value with the problem?
    - error rule: what validation rule failed for the problem?
    - additional context: (if helpful/possible) what part of the value has a problem?
    - suggested resolution: (if helpful/possible) how could the user fix the problem?
    - documentation link: (if helpful/possible) "Learn more: <docs URL>"
    """

    _value_: Detail

    ENTITY_001 = Detail(
        name="Entities - save_to but no entities",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'save_to' value is invalid. "
            "To save entity properties using the save_to column, add an entities sheet and "
            "declare an entity."
        ),
    )
    ENTITY_002 = Detail(
        name="Entities - duplicate save_to property",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'save_to' value is invalid. "
            "The save_to property '{saveto}' is already assigned by row '{other_row}'. "
            "Either remove or change one of these duplicate save_to property names."
        ),
    )
    ENTITY_003 = Detail(
        name="Entities - save_to in group or repeat row",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'save_to' value is invalid. "
            "Groups and repeats can't be saved as entity properties. "
            "Either remove or move the save_to value in this row."
        ),
    )
    ENTITY_004 = Detail(
        name="Entities - list_name not found",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'save_to' value is invalid. "
            "The entity list name '{dataset}' was not found on the entities sheet. "
            "Please either: check the spelling of the list name in the save_to value, or "
            "on the entities sheet add a row for this entity list, or check the spelling "
            "of existing entity list names."
        ),
    )
    ENTITY_005 = Detail(
        name="Entities - missing entity create label",
        msg=(
            "[row : {row}] On the 'entities' sheet, the entity declaration is invalid. "
            "The entity list name '{dataset}' does not have a label, but a 'label' is "
            "required when creating entities. Creating entities is indicated by using "
            "a 'create_if' expression, or by not using 'entity_id' expression. "
            "Please either: add a 'label' for this entity declaration, or to update "
            "entities instead provide an 'entity_id' (and optionally 'update_if') expression."
        ),
    )
    ENTITY_006 = Detail(
        name="Entities - missing entity upsert update_if",
        msg=(
            "[row : {row}] On the 'entities' sheet, the entity declaration is invalid. "
            "The entity list name '{dataset}' does not have an 'update_if' expression, "
            "but an 'update_if' is required when upserting entities. Upserting entities "
            "is indicated by using 'create_if' and 'entity_id' expressions. "
            "Please either: add an 'update_if' for this entity declaration, or to only "
            "create entities instead remove the 'entity_id' expression."
        ),
    )
    ENTITY_007 = Detail(
        name="Entities - missing entity update/upsert entity_id",
        msg=(
            "[row : {row}] On the 'entities' sheet, the entity declaration is invalid. "
            "The entity list name '{dataset}' does not have an 'entity_id' expression, "
            "but an 'entity_id' is required when updating entities. Updating entities "
            "is indicated by using 'entity_id' and/or 'update_if' expressions. "
            "Please either: add an 'entity_id' for this entity declaration, or to only "
            "create entities instead move the 'update_if' to 'create_if'."
        ),
    )
    ENTITY_008 = Detail(
        name="Entities - missing save_to prefix with multiple entities",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'save_to' value is invalid. "
            "When there is more than one entity declaration, 'save_to' names must be "
            "prefixed with the entity 'list_name' that the property belongs to. "
            "Please either: add the entity 'list_name' prefix separated with a '#' "
            "e.g. my_list#my_save_to (where 'my_list' is the entity 'list_name', and "
            "'my_save_to' is the 'save_to' property name), or remove all but one entity "
            "declarations."
        ),
    )
    ENTITY_009 = Detail(
        name="Entities - unsolvable meta/entity topology",
        msg=(
            "[row : {row}] On the 'entities' sheet, the entity declaration is invalid. "
            "Each container (survey, group, repeat) may have only one entity declaration, "
            "but there are no valid containers available in the scope: '{scope}', which "
            "has been allocated to the entity on row '{other_row}'. "
            "Please either: check which entities are referred to from the 'survey' sheet"
            "in the 'save_to' column, or check which questions are being referred to "
            "from the 'entities' sheet with variable references (such as in the 'label')."
        ),
    )
    ENTITY_011 = Detail(
        name="Entities - reference scope conflict (save_to conflicts with other ref)",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'save_to' value is invalid. "
            "The entity list name '{dataset}' has a reference in container scope '{other_scope}' "
            "which is not compatible with this 'save_to' reference in scope '{scope}'. "
            "Please either: check the spelling of the list name in the 'save_to', or "
            "copy either value into the desired container scope with a 'calculate' "
            "question then use that 'calculate' for the 'save_to'."
        ),
    )
    ENTITY_012 = Detail(
        name="Entities - reference scope conflict (variable conflicts with other ref)",
        msg=(
            "[row : {row}] On the 'entities' sheet, the entity declaration is invalid. "
            "The entity list name '{dataset}' has a reference in container scope '{other_scope}' "
            "which is not compatible with the variable reference to '{question}' in scope '{scope}'. "
            "Please either: check the spelling of the variable references, or "
            "copy either value into the desired container scope with a 'calculate' "
            "question then use that 'calculate' for the 'save_to'."
        ),
    )
    ENTITY_013 = Detail(
        name="Entities - save_to multiple delimiters",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'save_to' value is invalid. "
            "A 'save_to' value must have at most one '#' delimiter character. "
            "Please check the spelling of this 'save_to' value."
        ),
    )
    ENTITY_014 = Detail(
        name="Entities - missing secondary instance for update",
        msg=(
            "[row : {row}] On the 'entities' sheet, the entity declaration is invalid. "
            "The entity list name '{dataset}' does not match the name of a secondary instance, "
            "which is required when updating entities. "
            "Please either: add a question on the 'survey' sheet with the type "
            "'select_*_from_file' or 'csv-external', or check the spelling of existing "
            "questions using these types and the entity list name."
        ),
    )
    GEO_001 = Detail(
        name="Geo type - invalid non-empty background-geopoint calculation",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'calculation' column is invalid. "
            "For 'background-geopoint' questions, the 'calculation' column must be empty. "
            "Learn more: https://docs.getodk.org/form-question-types/#background-geopoint"
        ),
    )
    GEO_002 = Detail(
        name="Geo type - invalid empty background-geopoint trigger",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'trigger' column is invalid. "
            "For 'background-geopoint' questions, the 'trigger' column must not be empty. "
            "Learn more: https://docs.getodk.org/form-question-types/#background-geopoint "
        ),
    )
    HEADER_001 = Detail(
        name="Headers - invalid missing header row",
        msg=(
            "Invalid headers provided for sheet: '{sheet_name}'. For XLSForms, this may be due "
            "a missing header row, in which case add a header row as per the reference template "
            "https://xlsform.org/en/ref-table/. For internal API usage, may be due to a missing "
            "mapping for '{header}', in which case ensure that the full set of headers appear "
            "within the first 100 rows, or specify the header row in '{sheet_name}_header'."
        ),
    )
    HEADER_002 = Detail(
        name="Headers - invalid duplicate",
        msg=(
            "Invalid headers provided for sheet: '{sheet_name}'. Headers that are different "
            "names for the same column were found: '{other}', '{header}'. Rename or remove one "
            "of these columns."
        ),
    )
    HEADER_003 = Detail(
        name="Headers - invalid missing required header",
        msg=(
            "Invalid headers provided for sheet: '{sheet_name}'. One or more required column "
            "headers were not found: {missing}. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    HEADER_004 = Detail(
        name="Headers - invalid choices header",
        msg=(
            "[row : 1] On the 'choices' sheet, the '{column}' value is invalid. "
            "Column headers must not be empty and must not contain spaces. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    HEADER_005 = Detail(
        name="Headers - invalid entities header",
        msg=(
            "[row : 1] On the 'entities' sheet, one or more column names are invalid. "
            "The following column(s) are not supported by this version of pyxform: {columns}. "
            "Please either: check the spelling of the column names, remove the columns, "
            "or update pyxform."
        ),
    )
    INTERNAL_001 = Detail(
        name="Internal error - incorrectly processed question trigger data",
        msg=(
            "Internal error: "
            "PyXForm expected processed trigger data as a tuple, but received a "
            "type '{type}' with value '{value}'."
        ),
    )
    INTERNAL_002 = Detail(
        name="Internal error - reference source missing both property and question",
        msg=(
            "Internal error: "
            "Both property_name and question_name were None for ReferenceSource with "
            "path '{path}'."
        ),
    )
    INTERNAL_003 = Detail(
        name="Internal error - delimited expression parsing failed, grammar error",
        msg=(
            "Delimited expression parsing failed. "
            "Check the expression syntax, or try using delimiter escapes. "
            "Input string: {s}"
        ),
    )
    INTERNAL_004 = Detail(
        name="Internal error - delimited expression parsing failed, nested expression",
        msg=(
            "Delimited expression parsing failed. "
            "Expressions must not be nested inside another expression. "
            "Input string: {s}"
        ),
    )
    INTERNAL_005 = Detail(
        name="Internal error - delimited expression parsing failed, empty expression",
        msg=(
            "Delimited expression parsing failed. "
            "Expressions must not be empty or only contain whitespace characters. "
            "Input string: {s}"
        ),
    )
    LABEL_001 = Detail(
        name="Labels - invalid missing label in the choices sheet",
        msg=(
            "[row : {row}] On the 'choices' sheet, the 'label' value is invalid. "
            "Choices must have a label or media. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    LABEL_002 = Detail(
        name="Labels - invalid media 'big-image' with no media 'image'",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, a 'big-image' value is invalid. "
            "To use 'big-image' media, an 'image' media must be provided. "
            "When using translations, in each language, each 'big-image' must have an 'image'. "
            "Learn more: https://docs.getodk.org/form-styling/#bigger-images-for-panning-and-zooming"
        ),
    )
    LABEL_003 = Detail(
        name="Labels - invalid missing question label in the survey sheet",
        msg=(
            "[row : {row}] On the 'survey' sheet, the question label/hint/media is invalid. "
            "A question that may be displayed to a user must have a label, hint, or media "
            "(image, big-image, audio, or video). "
            "Learn more: https://docs.getodk.org/xlsform/#the-survey-sheet"
        ),
    )
    LABEL_004 = Detail(
        name="Labels - big image with no image in the same language",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, each 'big-image' needs an "
            "'image' in the same language. Add an 'image' for: {languages}. "
            "Learn more: https://docs.getodk.org/form-styling/#bigger-images-for-panning-and-zooming"
        ),
    )
    NAMES_001 = Detail(
        name="Names - invalid duplicate name in same context",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'name' value '{value}' is invalid. "
            "Questions, groups, and repeats must be unique within their nearest parent group "
            "or repeat, or the survey if not inside a group or repeat."
        ),
    )
    NAMES_002 = Detail(
        name="Names - invalid duplicate name in context (case-insensitive)",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'name' value '{value}' is problematic. "
            "The name is a case-insensitive match to another name. Questions, groups, and "
            "repeats should be unique within the nearest parent group or repeat, or the survey "
            "if not inside a group or repeat. Some data processing tools are not "
            "case-sensitive, so the current names may make analysis difficult."
        ),
    )
    NAMES_003 = Detail(
        name="Names - invalid repeat name same as survey",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'name' value '{value}' is invalid. "
            "Repeat names must not be the same as the survey root (which defaults to 'data')."
        ),
    )
    NAMES_004 = Detail(
        name="Names - invalid duplicate repeat name in the survey",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'name' value '{value}' is invalid. "
            "Repeat names must unique anywhere in the survey, at all levels of group or "
            "repeat nesting."
        ),
    )
    NAMES_005 = Detail(
        name="Names - invalid duplicate meta name in the survey",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'name' value 'meta' is invalid. "
            "The name 'meta' is reserved for form metadata."
        ),
    )
    NAMES_006 = Detail(
        name="Names - invalid missing name in the choices sheet",
        msg=(
            "[row : {row}] On the 'choices' sheet, the 'name' value is invalid. "
            "Choices must have a name. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    NAMES_007 = Detail(
        name="Names - invalid duplicate name in the choices sheet",
        msg=(
            "[row : {row}] On the 'choices' sheet, the 'name' value is invalid. "
            "Choice names must be unique for each choice list. "
            "If this is intentional, use the setting 'allow_choice_duplicates'. "
            "Learn more: https://xlsform.org/#choice-names."
        ),
    )
    NAMES_008 = Detail(
        name="Names - invalid character(s) in name (XML identifier)",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "Names must begin with a letter or underscore. After the first character, "
            "names may contain letters, digits, underscores, hyphens, or periods."
        ),
    )
    NAMES_009 = Detail(
        name="Names - invalid character(s) in name (XML identifier)(no sheet context)",
        msg=(
            "The '{name}' value is invalid. "
            "Names must begin with a letter or underscore. After the first character, "
            "names may contain letters, digits, underscores, hyphens, or periods."
        ),
    )
    NAMES_010 = Detail(
        name="Names - invalid character(s) in entity-related name (XML identifier)(underscores)",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "Names used here must not begin with two underscores."
        ),
    )
    NAMES_011 = Detail(
        name="Names - invalid character(s) in entity-related name (XML identifier)(period)",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "Names used here must not contain a period."
        ),
    )
    NAMES_012 = Detail(
        name="Names - invalid character(s) in entity-related name (XML identifier)(reserved words)",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "Names used here must not be 'name' or 'label' (case-insensitive)."
        ),
    )
    NAMES_013 = Detail(
        name="Names - possible sheet name misspelling",
        msg=(
            "The sheet names may be invalid. "
            "The sheet name '{sheet}' is recognised, and "
            "sheets with the following similar names were found: {candidates}. "
            "To ignore a sheet, prefix the name with an underscore, for example '_{sheet}'. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    NAMES_014 = Detail(
        name="Names - invalid duplicate name in the entities sheet",
        msg=(
            "[row : {row}] On the 'entities' sheet, the 'list_name' value is invalid. "
            "The 'list_name' column must not have any duplicate names."
        ),
    )
    NAMES_015 = Detail(
        name="Names - invalid missing name in the entities sheet",
        msg=(
            "[row : {row}] On the 'entities' sheet, the 'list_name' value is invalid. "
            "Entity lists must have a name."
        ),
    )
    NAMES_016 = Detail(
        name="Names - select list_name not found on choices sheet",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'type' value is invalid. "
            "The select list name was not found in the 'choices' sheet. "
            "Please add one or more rows to the 'choices' sheet for this list_name, or "
            "check the spelling of the list name in the 'type' column and existing "
            "choices 'list_name' rows."
        ),
    )
    NAMES_017 = Detail(
        name="Names - invalid duplicate name in the choices sheet (multiple duplicates)",
        msg=(
            "[row : {row}] On the 'choices' sheet, the 'name' value is invalid. "
            "Choice names must be unique for each choice list. "
            "The same issue occurs on the following other rows: {other_rows}. "
            "If this is intentional, use the setting 'allow_choice_duplicates'. "
            "Learn more: https://xlsform.org/#choice-names."
        ),
    )
    NAMES_018 = Detail(
        name="Names - invalid variable reference in choice name",
        msg=(
            "[row : {row}] On the 'choices' sheet, the 'name' value is invalid. "
            "A choice name must not contain a variable reference ('${{name}}'). "
            "If a choice list populated with previous answers is intended, "
            "a 'select one from repeat' may be used. "
            "Learn more: https://docs.getodk.org/form-logic/#generating-select-ones-from-repeats"
        ),
    )
    PYREF_001 = Detail(
        name="Variable reference - parsing failed",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "A variable reference ('${{name}}') must start with '${{', followed "
            "by a name from the 'survey' sheet 'name' column, and end with '}}'. "
            "Learn more: https://docs.getodk.org/form-logic/#variables"
        ),
    )
    PYREF_002 = Detail(
        name="Variable reference - parsing limit reached",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "A variable reference ('${{name}}') list must have a comma between each "
            "variable, for example: '${{q1}},${{q2}},${{q3}}'."
        ),
        # Does not include 'Learn more' link since this error is about multiple triggers.
    )
    PYREF_003 = Detail(
        name="Variable reference - name not found",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "A variable reference ('${{name}}') name must exist in the 'survey' sheet "
            "'name' column. The name '{q}' was not found. "
            "Learn more: https://docs.getodk.org/form-logic/#variables"
        ),
    )
    PYREF_004 = Detail(
        name="Variable reference - duplicate name",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "A variable reference ('${{name}}') name must be unique in the 'survey' sheet "
            "'name' column. The name '{q}' occurs more than once. "
            "Learn more: https://docs.getodk.org/form-logic/#variables"
        ),
    )
    RANGE_001 = Detail(
        name="Range type - parameter is not a number",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter '{name}' must be a number."
        ),
    )
    RANGE_002 = Detail(
        name="Range type - parameter is zero",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter '{name}' must not be '0' (zero)."
        ),
    )
    RANGE_003 = Detail(
        name="Range type - parameter larger than range",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter '{name}' must not be larger than "
            "the range (the difference between 'start' and 'end')."
        ),
    )
    RANGE_004 = Detail(
        name="Range type - parameter not a multiple of tick",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter '{name}' must be a multiple of 'step'."
        ),
    )
    RANGE_005 = Detail(
        name="Range type - parameter outside range",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter '{name}' must be "
            "between the 'start' and 'end' values, inclusive)."
        ),
    )
    RANGE_006 = Detail(
        name="Range type - tick_labelset not found",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter 'tick_labelset' must be a "
            "choice list name from the 'list_name' column on the choices sheet."
        ),
    )
    RANGE_007 = Detail(
        name="Range type - tick_labelset too many choices with no-ticks",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter 'tick_labelset' choice list "
            "must have only 2 items when the 'appearance' is 'no-ticks'."
        ),
    )
    RANGE_008 = Detail(
        name="Range type - parameter not compatible with appearance",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameters 'tick_interval', 'placeholder', "
            "and 'tick_labelset' are only supported for the appearances 'vertical', 'no-ticks', "
            "'vertical no-ticks', and the default (empty) horizontal."
        ),
    )
    RANGE_009 = Detail(
        name="Range type - tick_labelset choice is not a number",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter 'tick_labelset' choice values must "
            "all be numbers."
        ),
    )
    RANGE_010 = Detail(
        name="Range type - tick_labelset choice outside range",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter 'tick_labelset' choices must "
            "be between the 'start' and 'end' values, inclusive."
        ),
    )
    RANGE_011 = Detail(
        name="Range type - tick_labelset choice not a multiple of tick",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter 'tick_labelset' choices' values must "
            "be equal to the start of the range plus a multiple of '{name}'."
        ),
    )
    RANGE_012 = Detail(
        name="Range type - tick_labelset choices not start/end for no-ticks",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "For the 'range' question type, the parameter 'tick_labelset' choice list values may only"
            "match the range 'start' and 'end' values when the 'appearance' is 'no-ticks'."
        ),
    )
    SETTING_001 = Detail(
        name="Settings sheet - yes/no setting not resolved",
        msg=(
            "On the 'settings' sheet, the '{name}' value may need to be updated. "
            "The '{name}' setting expects one of: true/false/yes/no, but the value '{value}' "
            "was not recognised. The default value '{default}' will be used instead. "
            "Learn more: https://docs.getodk.org/xlsform/#the-settings-sheet"
        ),
    )
    SURVEY_001 = Detail(
        name="Survey sheet - unmatched group/repeat/loop end",
        msg=(
            "[row : {row}] Unmatched 'end_{type}'. "
            "No matching 'begin_{type}' was found for the name '{name}'."
        ),
    )
    SURVEY_002 = Detail(
        name="Survey sheet - unmatched group/repeat/loop begin",
        msg=(
            "[row : {row}] Unmatched 'begin_{type}'. "
            "No matching 'end_{type}' was found for the name '{name}'."
        ),
    )
    SURVEY_003 = Detail(
        name="Survey sheet - invalid geoshape/geotrace parameter 'incremental'",
        msg=(
            "[row : {row}] On the '{sheet}' sheet, the '{column}' value is invalid. "
            "For geoshape and geotrace questions, the 'incremental' parameter may either "
            "be 'true' or not included."
        ),
    )
    SURVEY_004 = Detail(
        name="Survey sheet - parameters parsing failed",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "Parameters must be in the form of 'key1=value1 key2=value2."
        ),
    )
    SURVEY_005 = Detail(
        name="Survey sheet - parameters unknown key",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "The accepted parameter keys for this question type are '{accepted}'. "
            "The following are invalid parameter key(s): '{rejected}'."
        ),
    )
    SURVEY_006 = Detail(
        name="Survey sheet - invalid geo parameter 'reference-geometry'",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "The 'reference-geometry' parameter must either match a secondary instance "
            "name (a choices list_name, an entities list_name, or the base name of an "
            "attached file), or be a reference variable containing the name of a repeat."
        ),
    )
    SURVEY_007 = Detail(
        name="Survey sheet - invalid geo parameter 'capture-accuracy'",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "The 'capture-accuracy' parameter must have a numeric value."
        ),
    )
    SURVEY_008 = Detail(
        name="Survey sheet - invalid geo parameter 'warning-accuracy'",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "The 'warning-accuracy' parameter must have a numeric value."
        ),
    )
    SURVEY_009 = Detail(
        name="Survey sheet - invalid geo parameter 'allow-mock-accuracy'",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'parameters' value is invalid. "
            "The 'allow-mock-accuracy' parameter must be either 'true' or 'false'."
        ),
    )
    SURVEY_010 = Detail(
        name="Survey sheet - invalid external instance in repeat",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'type' value is invalid. "
            "External instances must not be placed inside a repeat. "
            "Move this question out of the repeat, or choose a different question type."
        ),
    )
    SURVEY_011 = Detail(
        name="Survey sheet - sheet missing",
        msg=(
            "The sheet names are invalid. "
            "A sheet named 'survey' must be provided. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    SURVEY_012 = Detail(
        name="Survey sheet - sheet missing, possible misspelling",
        msg=(
            "The sheet names are invalid. "
            "A sheet named 'survey' must be provided. "
            "Sheets with the following similar names were found: {candidates}. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    SURVEY_013 = Detail(
        name="Survey sheet - select type with no (external) choices sheet.",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'type' value is invalid. "
            "To use this 'select' question type, a sheet named '{missing}' must be provided. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    SURVEY_014 = Detail(
        name="Survey sheet - select type with no (external) choices sheet, possible misspelling.",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'type' value is invalid. "
            "To use this 'select' question type, a sheet named '{missing}' must be provided. "
            "Sheets with the following similar names were found: {candidates}. "
            "Learn more: https://xlsform.org/en/#setting-up-your-worksheets"
        ),
    )
    SURVEY_015 = Detail(
        name="Survey sheet - trigger target not user-visible.",
        msg=(
            "[row : {row}] On the 'survey' sheet, the 'trigger' value is invalid. "
            "A question must be user-visible to act as a trigger. "
            "The question '{q}' is not user-visible. Update the question to add a "
            "label / hint / media, or specify a different trigger question. "
            "Learn more: https://docs.getodk.org/form-logic/#triggering-calculations-on-value-change"
        ),
    )


class PyXFormError(Exception):
    """Common base class for pyxform exceptions."""

    def __init__(
        self, *args, code: ErrorCode | None = None, context: dict[str, Any] | None = None
    ) -> None:
        """
        :param args: Args for the base exception, such as a pre-formatted error message.
        :param code: If provided, used for an error message template.
        :param context: If provided, used to format the error message template.
        """
        super().__init__(*args)
        self.code: ErrorCode | None = code
        self.context: dict = context or {}

    def __str__(self):
        return self.__repr__()

    def __repr__(self):
        if self.code:
            if len(self.code.value.field_names) == 0:
                return self.code.value.msg
            elif self.context:
                return self.code.value.format(**self.context)
            else:
                # If there's somehow no context for creating a helpful message, at least
                # try to give some kind of normal-looking indication of the type of issue.
                return self.code.value.name
        elif self.args[0]:
            return self.args[0]
        else:
            return super().__repr__()


class ValidationError(PyXFormError):
    """Common base class for pyxform validation exceptions."""


class PyXFormReadError(PyXFormError):
    """Common base class for pyxform exceptions occuring during reading XLSForm data."""
