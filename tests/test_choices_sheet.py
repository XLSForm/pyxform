from pyxform import constants as co
from pyxform.errors import ErrorCode

from tests.pyxform_test_case import PyxformTestCase
from tests.xpath_helpers.choices import xpc
from tests.xpath_helpers.questions import xpq


class TestChoicesSheet(PyxformTestCase):
    def test_numeric_choice_names__for_static_selects__allowed(self):
        """Test numeric choice names for static selects."""
        self.assertPyxformXform(
            md="""
            | survey   |                    |      |       |
            |          | type               | name | label |
            |          | select_one choices | a    | A     |
            | choices  |                    |      |       |
            |          | list_name          | name | label |
            |          | choices            | 1    | One   |
            |          | choices            | 2    | Two   |
            """,
            xml__xpath_match=[
                xpc.model_instance_choices_label("choices", (("1", "One"), ("2", "Two"))),
                xpq.body_select1_itemset("a"),
            ],
        )

    def test_numeric_choice_names__for_dynamic_selects__allowed(self):
        """Test numeric choice names for dynamic selects."""
        self.assertPyxformXform(
            md="""
            | survey   |                    |      |       |               |
            |          | type               | name | label | choice_filter |
            |          | select_one choices | a    | A     | true()        |
            | choices  |                    |      |       |
            |          | list_name          | name | label |
            |          | choices            | 1    | One   |
            |          | choices            | 2    | Two   |
            """,
            xml__xpath_match=[
                xpc.model_instance_choices_label("choices", (("1", "One"), ("2", "Two"))),
                xpq.body_select1_itemset("a"),
            ],
        )

    def test_choices_without_labels__for_static_selects__error(self):
        """Should raise an error if a label and media are missing."""
        md = """
        | survey |
        || type          | name | label |
        || select_one c1 | q1   | Q1    |

        | choices |
        || list_name | name | {case} |
        || c1        | n1   |        |
        """
        cases = ("", "label", "label::English (en)", "audio", "image", "video")
        for case in cases:
            with self.subTest(msg=case):
                self.assertPyxformXform(
                    md=md.format(case=case),
                    errored=True,
                    error__contains=[ErrorCode.LABEL_001.value.format(row=2)],
                )

    def test_choices_without_labels__for_dynamic_selects__error(self):
        """Should raise an error if a label and media are missing."""
        md = """
        | survey |
        || type          | name | label | choice_filter |
        || select_one c1 | q1   | Q1    | true()        |

        | choices |
        || list_name | name | {case} |
        || c1        | n1   |        |
        """
        cases = ("", "label", "label::English (en)", "audio", "image", "video")
        for case in cases:
            with self.subTest(msg=case):
                self.assertPyxformXform(
                    md=md.format(case=case),
                    errored=True,
                    error__contains=[ErrorCode.LABEL_001.value.format(row=2)],
                )

    def test_choices_without_labels__for_static_selects__media__ok(self):
        """Should not raise an error if a label or media is provided."""
        md = """
        | survey |
        || type          | name | label |
        || select_one c1 | q1   | Q1    |

        | choices |
        || list_name | name | {case} |
        || c1        | n1   | N1     |
        """
        cases = ("label", "label::English (en)", "audio", "image", "video")
        for case in cases:
            with self.subTest(msg=case):
                self.assertPyxformXform(
                    md=md.format(case=case),
                    xml__xpath_match=[
                        xpq.body_select1_itemset("q1"),
                        """
                        /h:html/h:head/x:model/x:instance[@id='c1']/x:root/x:item[
                          x:name[text()='n1']
                          and (x:label='N1' or x:itextId='c1-0')
                        ]
                        """,
                    ],
                )

    def test_choices_without_labels__for_dynamic_selects__media__ok(self):
        """Should not raise an error if a label or media is provided."""
        md = """
        | survey |
        || type          | name | label | choice_filter |
        || text          | q1   | Q1    |               |
        || select_one c1 | q2   | Q2    | true()        |

        | choices |
        || list_name | name | {case}  |
        || c1        | n1   | ${{q1}} |
        """
        cases = ("label", "label::English (en)", "audio", "image", "video")
        for case in cases:
            with self.subTest(msg=case):
                self.assertPyxformXform(
                    md=md.format(case=case),
                    xml__xpath_match=[
                        xpq.body_select1_itemset("q2"),
                        """
                        /h:html/h:head/x:model/x:instance[@id='c1']/x:root/x:item[
                          x:name[text()='n1']
                          and (x:label='N1' or x:itextId='c1-0')
                        ]
                        """,
                    ],
                )

    def test_choices_extra_columns_output_order_matches_xlsform(self):
        """Should find that element order matches column order."""
        md = """
        | survey   |                    |      |       |
        |          | type               | name | label |
        |          | select_one choices | a    | A     |
        | choices  |                    |      |       |
        |          | list_name          | name | label | geometry                 |
        |          | choices            | 1    | one   | 46.5841618 7.0801379 0 0 |
        |          | choices            | 2    | two   | 35.8805082 76.515057 0 0 |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                """
                /h:html/h:head/x:model/x:instance[@id='choices']/x:root/x:item[
                  ./x:name = ./x:*[text() = '1']
                  and ./x:geometry = ./x:*[text() = '46.5841618 7.0801379 0 0']
                ]
                """,
                """
                /h:html/h:head/x:model/x:instance[@id='choices']/x:root/x:item[
                  ./x:name = ./x:*[text() = '2']
                  and ./x:geometry = ./x:*[text() = '35.8805082 76.515057 0 0']
                ]
                """,
            ],
        )

    def test_unreferenced_lists_included_in_output(self):
        """Should find all specified choice lists in the output, even if unreferenced."""
        md = """
        | survey  |
        |         | type               | name | label |
        |         | select_one choices | a    | A     |
        | choices |
        |         | list_name | name | label |
        |         | choices   | 1    | Y     |
        |         | choices   | 2    | N     |
        |         | choices2  | 1    | Y     |
        |         | choices2  | 2    | N     |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpc.model_instance_choices_label("choices", (("1", "Y"), ("2", "N"))),
                xpc.model_instance_choices_label("choices2", (("1", "Y"), ("2", "N"))),
            ],
        )

    def test_duplicate_choices_without_setting(self):
        self.assertPyxformXform(
            md="""
            | survey  |                 |          |          |
            |         | type            | name     | label    |
            |         | select_one list | S1       | s1       |
            | choices |                 |          |          |
            |         | list name       | name     | label    |
            |         | list            | a        | option a |
            |         | list            | b        | option b |
            |         | list            | b        | option c |
            """,
            errored=True,
            error__contains=[ErrorCode.NAMES_007.value.format(row=4)],
        )

    def test_multiple_duplicate_choices_without_setting(self):
        self.assertPyxformXform(
            md="""
            | survey  |                 |          |          |
            |         | type            | name     | label    |
            |         | select_one list | S1       | s1       |
            | choices |                 |          |          |
            |         | list name       | name     | label    |
            |         | list            | a        | option a |
            |         | list            | a        | option b |
            |         | list            | b        | option c |
            |         | list            | b        | option d |
            """,
            errored=True,
            error__contains=[
                ErrorCode.NAMES_017.value.format(row="3", other_rows="5"),
            ],
        )

    def test_multiple_duplicate_choices_without_setting__with_comma(self):
        md = """
        | survey |
        || type          | name | label |
        || select_one c1 | q1   | Q1    |

        | choices |
        || list name | name | label |
        || c1        | n1    | N1   |
        || c1        | n1    | N1   |
        || c1        | n2    | N2   |
        || c1        | n2    | N2   |
        || c1        | n3    | N3   |
        || c1        | n3    | N3   |
        """
        self.assertPyxformXform(
            md=md,
            errored=True,
            error__contains=[
                ErrorCode.NAMES_017.value.format(row="3", other_rows="5, 7"),
            ],
        )

    def test_duplicate_choices_with_setting_not_set_to_yes(self):
        self.assertPyxformXform(
            md="""
            | survey  |                 |          |          |
            |         | type            | name     | label    |
            |         | select_one list | S1       | s1       |
            | choices |                 |          |          |
            |         | list name       | name     | label    |
            |         | list            | a        | option a |
            |         | list            | b        | option b |
            |         | list            | b        | option c |
            | settings |                |          |          |
            |          | id_string    | allow_choice_duplicates   |
            |          | Duplicates   | Bob                       |
            """,
            errored=True,
            error__contains=[ErrorCode.NAMES_007.value.format(row=4)],
        )

    def test_duplicate_choices_with_allow_choice_duplicates_setting(self):
        md = """
            | survey  |                 |      |       |
            |         | type            | name | label |
            |         | select_one list | S1   | s1    |
            | choices |                 |      |       |
            |         | list name       | name | label |
            |         | list            | a    | A     |
            |         | list            | b    | B     |
            |         | list            | b    | C     |
            | settings |                |                         |
            |          | id_string      | allow_choice_duplicates |
            |          | Duplicates     | Yes                     |
            """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpc.model_instance_choices_label(
                    "list", (("a", "A"), ("b", "B"), ("b", "C"))
                ),
                xpq.body_select1_itemset("S1"),
            ],
        )

    def test_duplicate_choices_with_allow_choice_duplicates_setting_and_translations(
        self,
    ):
        md = """
            | survey  |                 |      |       |
            |         | type            | name | label::en | label::ko |
            |         | select_one list | S1   | s1        | 질문 1     |
            | choices |                 |      |                |
            |         | list name       | name | label::en      | label::ko |
            |         | list            | a    | Pass           | 패스       |
            |         | list            | b    | Fail           | 실패       |
            |         | list            | c    | Skipped        | 건너뛴     |
            |         | list            | c    | Not Applicable | 해당 없음  |
            | settings |                |                         |
            |          | id_string      | allow_choice_duplicates |
            |          | Duplicates     | Yes                     |
            """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpc.model_itext_choice_text_label_by_pos(
                    "en",
                    "list",
                    ("Pass", "Fail", "Skipped", "Not Applicable"),
                ),
                xpc.model_itext_choice_text_label_by_pos(
                    "ko",
                    "list",
                    ("패스", "실패", "건너뛴", "해당 없음"),
                ),
            ],
        )

    def test_choice_list_without_duplicates_is_successful(self):
        md = """
            | survey  |                 |      |       |
            |         | type            | name | label |
            |         | select_one list | S1   | s1    |
            | choices |                 |      |       |
            |         | list name       | name | label |
            |         | list            | a    | A     |
            |         | list            | b    | B     |
            | settings |              |                         |
            |          | id_string    | allow_choice_duplicates |
            |          | Duplicates   | Yes                     |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpc.model_instance_choices_label("list", (("a", "A"), ("b", "B"))),
                xpq.body_select1_itemset("S1"),
            ],
        )

    def test_label_from_reference(self):
        """Should find the label is an output node using the reference."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | label |
        | | c1        | n1   | ${q1} |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpc.model_instance_choices_itext("c1", ("n1",)),
                """
                /h:html/h:head/x:model/x:itext/x:translation[@lang='default']
                  /x:text[@id='c1-0']/x:value[
                    not(@form)
                    and normalize-space(./text())=''
                    and ./x:output[@value=' /test_name/q1 ']
                  ]
                """,
            ],
        )

    def test_label_from_reference__translated(self):
        """Should find the label is an output node using the reference."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | label::English (en) |
        | | c1        | n1   | ${q1}               |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpc.model_instance_choices_itext("c1", ("n1",)),
                """
                /h:html/h:head/x:model/x:itext/x:translation[@lang='English (en)']
                  /x:text[@id='c1-0']/x:value[
                    not(@form)
                    and normalize-space(./text())=''
                    and ./x:output[@value=' /test_name/q1 ']
                  ]
                """,
            ],
        )

    def test_label_from_reference__name_not_found__error(self):
        """Should raise an error if the referenced name is not in the survey sheet."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | label  |
        | | c1        | n1   | ${q1x} |
        """
        self.assertPyxformXform(
            md=md,
            errored=True,
            error__contains=[
                ErrorCode.PYREF_003.value.format(
                    sheet="choices", column="label", row=2, q="q1x"
                )
            ],
        )

    def test_label_from_reference__name_not_found__translated__error(self):
        """Should raise an error if the referenced name is not in the survey sheet."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | label::English (en) |
        | | c1        | n1   | ${q1x}              |
        """
        self.assertPyxformXform(
            md=md,
            errored=True,
            error__contains=[
                ErrorCode.PYREF_003.value.format(
                    sheet="choices", column="label::English (en)", row=2, q="q1x"
                )
            ],
        )

    def test_media_from_reference(self):
        """Should find the media is an output node using the reference."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | audio |
        | | c1        | n1   | ${q1} |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpc.model_instance_choices_itext("c1", ("n1",)),
                # e.g. ' jr://audio/<output value=" /test_name/q1 "</output> '
                """
                /h:html/h:head/x:model/x:itext/x:translation[@lang='default']
                  /x:text[@id='c1-0']/x:value[
                    @form='audio'
                    and normalize-space(./text())='jr://audio/'
                    and ./x:output[@value=' /test_name/q1 ']
                  ]
                """,
            ],
        )

    def test_media_from_reference__translated(self):
        """Should find the media is an output node using the reference."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | audio::English (en) |
        | | c1        | n1   | ${q1}               |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpc.model_instance_choices_itext("c1", ("n1",)),
                """
                /h:html/h:head/x:model/x:itext/x:translation[@lang='English (en)']
                  /x:text[@id='c1-0']/x:value[
                    @form='audio'
                    and normalize-space(./text())='jr://audio/'
                    and ./x:output[@value=' /test_name/q1 ']
                  ]
                """,
            ],
        )

    def test_media_from_reference__name_not_found__error(self):
        """Should raise an error if the referenced name is not in the survey sheet."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | audio  |
        | | c1        | n1   | ${q1x} |
        """
        self.assertPyxformXform(
            md=md,
            errored=True,
            error__contains=[
                ErrorCode.PYREF_003.value.format(
                    sheet="choices", column="audio", row=2, q="q1x"
                )
            ],
        )

    def test_media_from_reference__name_not_found__translated__error(self):
        """Should raise an error if the referenced name is not in the survey sheet."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | audio::English (en) |
        | | c1        | n1   | ${q1x}              |
        """
        self.assertPyxformXform(
            md=md,
            errored=True,
            error__contains=[
                ErrorCode.PYREF_003.value.format(
                    sheet="choices", column="audio::English (en)", row=2, q="q1x"
                )
            ],
        )

    def test_reference_in_extra_columns__not_resolved(self):
        """Should find that references in extra choices columns are not resolved."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | label | extra |
        | | c1        | n1   | N1    | ${q1} |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                """
                /h:html/h:head/x:model/x:instance[@id='c1']/x:root/x:item[
                  ./x:name/text()='n1'
                  and ./x:label/text()='N1'
                  and ./x:extra/text()='${q1}'
                ]
                """,
            ],
        )

    def test_reference_in_extra_columns__not_validated(self):
        """Should find that references in extra choices columns are not validated."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |
        | | audio         | q2   | Q2    |

        | choices |
        | | list_name | name | label | unknown  | bad_syntax |
        | | c1        | n1   | N1    | ${q1x}   | ${}        |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                """
                /h:html/h:head/x:model/x:instance[@id='c1']/x:root/x:item[
                  ./x:name/text()='n1'
                  and ./x:label/text()='N1'
                  and ./x:unknown/text()='${q1x}'
                  and ./x:bad_syntax/text()='${}'
                ]
                """
            ],
        )

    def test_reference_in_extra_columns__between_columns_of_interest(self):
        """Should find that references are not resolved if the extra columns are interspersed."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | extra | name | label |
        | | c1        | ${q1} | n1   | N1    |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                """
                /h:html/h:head/x:model/x:instance[@id='c1']/x:root/x:item[
                  ./x:name/text()='n1'
                  and ./x:label/text()='N1'
                  and ./x:extra/text()='${q1}'
                ]
                """,
            ],
        )

    def test_reference_in_name__error(self):
        """Should raise an error if a choice name contains a variable reference."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name   | label |
        | | c1        | {case} | N1    |
        """
        cases = ("${q1}", "choice ${q1}", "max(${q1})", "${q1}/../../value")
        for case in cases:
            with self.subTest(case):
                self.assertPyxformXform(
                    md=md.format(case=case),
                    errored=True,
                    error__contains=[ErrorCode.NAMES_018.value.format(row=2)],
                )

    def test_missing_name__error(self):
        """Should raise an error if a name is missing in the choices sheet."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | label |
        | | c1        |      | N1    |
        """
        self.assertPyxformXform(
            md=md,
            errored=True,
            error__contains=[ErrorCode.NAMES_006.value.format(row=2)],
        )

    def test_name_not_validated_as_xml_name(self):
        """Should not raise an error if a name has invalid XML name characters."""
        # This test is to establish documentation of current behaviour, but could be
        # expanded to cover more use cases. User docs may encourage stricter name rules
        # to avoid data integration problems. Relevant evidence for behaviour seems to be:
        #
        # 1. Commit 803303a9 (2011-04-28) disabled XML name validation for the
        #    `Option(SurveyElement)` class to allow numeric choices.
        # 2. XForms 1.0, ODK XForms spec, and xlsforms.org spec don't constrain the choice
        #    name, so they may include characters not allowed anywhere in XML names, such
        #    as commas, whitespace, special characters, or emoji.
        # 3. Choice names aren't used as XML elements in the XForm:
        #    - in the choices instance XML, they are a text node `<name>123</name>`
        #    - in the itext XML, they are referenced by position `<text id="yes_no-1"/>`
        #    - when choices were in the body, they were a text node `<value>123</value>`
        # 4. Validate/javarosa doesn't seem to check/warn/error for choice names that are
        #    invalid XML names.
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | label |
        | | c1        | .n   | N1    |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[xpc.model_instance_choices_label("c1", ((".n", "N1"),))],
        )

    def test_choice_name_is_type__ok(self):
        """Should find that a choice name can be 'type' without error."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one c1 | q1   | Q1    |

        | choices |
        | | list_name | name | label |
        | | c1        | type | N1    |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[xpc.model_instance_choices_label("c1", (("type", "N1"),))],
        )

    def test_choice_name_same_as_select_name__ok(self):
        """Should find that the select and choice list/name can be the same without error."""
        md = """
        | survey |
        | | type          | name | label |
        | | select_one q1 | q1   | Q1    |

        | choices |
        | | list_name | name | label |
        | | q1        | q1   | Q1    |
        """
        self.assertPyxformXform(
            md=md,
            xml__xpath_match=[
                xpq.model_instance_item("q1"),
                xpc.model_instance_choices_label("q1", (("q1", "Q1"),)),
                xpq.model_instance_bind("q1", "string"),
                xpq.body_control("q1", "select1"),
            ],
        )

    def test_validate_big_image_with_no_image__error(self):
        """Should raise an error if 'big-image' is provided with no 'image'."""
        md = """
        | survey |
        || type          | name | label |
        || select_one c1 | q1   | Q1    |

        | choices |
        || list_name | name | big-image |
        || c1        | n1   | N1.png    |
        """
        self.assertPyxformXform(
            md=md,
            errored=True,
            error__contains=[ErrorCode.LABEL_002.value.format(row=2, sheet=co.CHOICES)],
        )

    def test_validate_big_image__missing_translated_image(self):
        """A thumbnail in a different language cannot satisfy a choice's big image."""
        md = """
        | survey |
        || type          | name | label |
        || select_one c1 | q1   | Q1    |
        | choices |
        || list_name | name | image::En (en) | big-image::En (en) | image::Fr (fr) | big-image::Fr (fr) |
        || c1        | n1   | en.png         | en-big.png         |                | fr-big.png         |
        """
        self.assertPyxformXform(
            md=md,
            errored=True,
            error__contains=[
                "[row : 2] On the 'choices' sheet",
                "Add an 'image' for: 'Fr (fr)'.",
            ],
        )

    def test_validate_big_image__unqualified_big_image_uses_form_default(self):
        """An extra thumbnail is fine; a plain big image needs the default thumbnail."""
        md = """
        | survey |
        || type          | name | label |
        || select_one c1 | q1   | Q1    |
        | choices |
        || list_name | name | image::En (en) | image::Fr (fr) | big-image  |
        || c1        | n1   | en.png         | {fr_image}     | fr-big.png |
        | settings |
        || default_language |
        || Fr (fr)          |
        """
        self.assertPyxformXform(
            md=md.format(fr_image="fr.png"),
            xml__contains=["jr://images/fr.png", "jr://images/fr-big.png"],
        )
        self.assertPyxformXform(
            md=md.format(fr_image=""),
            errored=True,
            error__contains=["Add an 'image' for: 'Fr (fr)'."],
        )
