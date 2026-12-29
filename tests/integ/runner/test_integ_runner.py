# pylint: disable=C0302
"""
Integ test for runner.py
"""
import os
from pathlib import Path

import pytest

from rpdk.guard_rail.core.data_types import GuardRuleResult, Stateful, Stateless
from rpdk.guard_rail.core.runner import exec_compliance
from rpdk.guard_rail.utils.arg_handler import collect_schemas


@pytest.mark.parametrize(
    "collected_schemas,collected_rules,non_compliant_rules,warning_rules",
    [
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/sample-schema.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_primary_identifier_is_read_or_create_only": {
                    GuardRuleResult(
                        check_id="PID003",
                        message="primaryIdentifier MUST be either readOnly or createOnly",
                        path="/primaryIdentifier/2",
                    )
                },
                "verify_property_notation_for_immutable_properties": {
                    GuardRuleResult(
                        check_id="PR005",
                        message="primaryIdentifier MUST have properties defined in the schema",
                        path="/primaryIdentifier/2",
                    ),
                    GuardRuleResult(
                        check_id="PR007",
                        message="readOnlyProperties MUST have properties defined in the schema",
                        path="/readOnlyProperties/2",
                    ),
                },
                "verify_property_notation_for_mutable_properties": {
                    GuardRuleResult(
                        check_id="PR006",
                        message="createOnlyProperties MUST have properties defined in the schema",
                        path="/createOnlyProperties/1",
                    ),
                    GuardRuleResult(
                        check_id="PR008",
                        message="writeOnlyProperties MUST have properties defined in the schema",
                        path="/writeOnlyProperties/1",
                    ),
                },
                "ensure_tagging_is_specified": {
                    GuardRuleResult(
                        check_id="TAG002",
                        message="`tagging` MUST be specified",
                        path="",
                    )
                },
                "ensure_resource_create_handler_exists_and_have_permissions": {
                    GuardRuleResult(
                        check_id="PER002",
                        message="Resource MUST NOT specify wildcard permissions for create handler",
                        path="/handlers/create/permissions/3",
                    ),
                    GuardRuleResult(
                        check_id="PER002",
                        message="Resource MUST NOT specify wildcard permissions for create handler",
                        path="/handlers/create/permissions/2",
                    ),
                },
                "ensure_resource_update_handler_exists_and_have_permissions": {
                    GuardRuleResult(
                        check_id="PER007",
                        message="Resource MUST NOT specify wildcard permissions for update handler",
                        path="/handlers/update/permissions/7",
                    ),
                    GuardRuleResult(
                        check_id="PER007",
                        message="Resource MUST NOT specify wildcard permissions for update handler",
                        path="/handlers/update/permissions/8",
                    ),
                },
                "ensure_resource_read_handler_exists_and_have_permissions": {
                    GuardRuleResult(
                        check_id="PER004",
                        message="Resource MUST NOT specify wildcard permissions for read handler",
                        path="/handlers/read/permissions/2",
                    ),
                    GuardRuleResult(
                        check_id="PER004",
                        message="Resource MUST NOT specify wildcard permissions for read handler",
                        path="/handlers/read/permissions/3",
                    ),
                },
                "ensure_resource_delete_handler_exists_and_have_permissions": {
                    GuardRuleResult(
                        check_id="PER009",
                        message="Resource MUST NOT specify wildcard permissions for delete handler",
                        path="/handlers/delete/permissions/1",
                    ),
                    GuardRuleResult(
                        check_id="PER009",
                        message="Resource MUST NOT specify wildcard permissions for delete handler",
                        path="/handlers/delete/permissions/0",
                    ),
                },
                "ensure_resource_list_handler_exists_and_have_permissions": {
                    GuardRuleResult(
                        check_id="PER011",
                        message="Resource MUST NOT specify wildcard permissions for list handler",
                        path="/handlers/list/permissions/1",
                    ),
                    GuardRuleResult(
                        check_id="PER011",
                        message="Resource MUST NOT specify wildcard permissions for list handler",
                        path="/handlers/list/permissions/0",
                    ),
                },
            },
            {
                "ensure_properties_do_not_support_multitype": {
                    GuardRuleResult(
                        check_id="COM002",
                        message="type MUST NOT have combined definition",
                        path="/properties/KeyPolicy/type",
                    )
                },
                "ensure_arn_properties_contain_pattern": {
                    GuardRuleResult(
                        check_id="ARN002",
                        message="arn related property MUST have pattern specified",
                        path="",
                    )
                },
                "check_if_taggable_is_used": {
                    GuardRuleResult(
                        check_id="TAG001",
                        message="`taggable` is deprecated, please used `tagging` property",
                        path="/taggable",
                    )
                },
                "ensure_description_is_descriptive": {
                    GuardRuleResult(
                        check_id="GN001",
                        message="description should start with `Resource Type definition for ...`",
                        path="/description",
                    )
                },
            },
        ),
        (
            # this particular test case makes sure that evaluation does not
            # procude duplicate checks, as guard returns dups when working with
            # collections
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-no-update-handler-incorrect-identifier.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_primary_identifier_is_read_or_create_only": {
                    GuardRuleResult(
                        check_id="PID003",
                        message="primaryIdentifier MUST be either readOnly or createOnly",
                        path="/primaryIdentifier/0",
                    )
                },
            },
            {
                "ensure_resource_update_handler_exists_and_have_permissions": {
                    GuardRuleResult(
                        check_id="PER005",
                        message="Resource SHOULD implement update handler",
                        path="",
                    )
                }
            },
        ),
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-update-handler-no-permissions.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_resource_update_handler_exists_and_have_permissions": {
                    GuardRuleResult(
                        check_id="PER006",
                        message="Resource update handler MUST have permissions list specified",
                        path="",
                    )
                },
            },
            {},
        ),
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-update-handler-empty-permissions.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_resource_update_handler_exists_and_have_permissions": {
                    GuardRuleResult(
                        check_id="PER006",
                        message="Resource update handler MUST have non-empty permissions",
                        path="/handlers/update/permissions",
                    )
                },
            },
            {},
        ),
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-malformed-tag-property.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG013",
                        message="`tagProperty` MUST specify property defined in the schema",
                        path="/tagging/tagProperty",
                    ),
                    GuardRuleResult(
                        check_id="TAG012",
                        message="Resource MUST provide `permissions` if `tagging.taggable` is true",
                        path="",
                    ),
                },
            },
            {},
        ),
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-tag-property-writeonly.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG014",
                        message="`tagProperty` MUST NOT be a part of `writeOnlyProperties`",
                        path="/tagging/tagProperty",
                    ),
                    GuardRuleResult(
                        check_id="TAG012",
                        message="Resource MUST provide `permissions` if `tagging.taggable` is true",
                        path="",
                    ),
                },
            },
            {},
        ),
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-tag-property-createonly-updatable.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG012",
                        message="Resource MUST provide `permissions` if `tagging.taggable` is true",
                        path="",
                    ),
                },
            },
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG017",
                        message="`tagProperty` MUST NOT be a part of `createOnlyProperties`",
                        path="/tagging/tagProperty",
                    ),
                    GuardRuleResult(
                        check_id="TAG018",
                        message="`tagProperty` MUST NOT be a part of `createOnlyProperties` when `tagUpdatable` is true",
                        path="/tagging/tagUpdatable",
                    ),
                },
            },
        ),
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-tag-property-createonly.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG012",
                        message="Resource MUST provide `permissions` if `tagging.taggable` is true",
                        path="",
                    ),
                },
            },
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG017",
                        message="`tagProperty` MUST NOT be a part of `createOnlyProperties`",
                        path="/tagging/tagProperty",
                    ),
                },
            },
        ),
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-primary-id-writeonly.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_primary_identifier_exists_and_not_empty": {
                    GuardRuleResult(
                        check_id="PID004",
                        message="primaryIdentifier MUST NOT be part of writeOnlyProperties",
                        path="/primaryIdentifier/0",
                    )
                },
            },
            {},
        ),
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-primary-id-nested.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_primary_identifier_is_not_nested": {
                    GuardRuleResult(
                        check_id="PID005",
                        message="primaryIdentifier MUST NOT be a nested property path",
                        path="/primaryIdentifier/0",
                    )
                },
            },
            {},
        ),
    ],
)
def test_exec_compliance_stateless(
    collected_schemas, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateless"""
    payload: Stateless = Stateless(schemas=collected_schemas, rules=collected_rules)
    compliance_result = exec_compliance(payload)[0]

    # Assert for non-compliant rules
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )
    # Assert for warning rules
    for warning_rule, warning_result in warning_rules.items():
        assert warning_rule in compliance_result.warning
        assert warning_result == compliance_result.warning[warning_rule]


@pytest.mark.parametrize(
    "collected_schemas,non_compliant_rules",
    [
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/sample-schema-create-only-pid.json"
                        )
                    )
                ]
            ),
            {
                "ensure_primary_identifier_is_read_or_create_only": {
                    GuardRuleResult(
                        check_id="PID003",
                        message="primaryIdentifier MUST be either readOnly or createOnly",
                        path="/primaryIdentifier/0",
                    )
                },
            },
        ),
    ],
)
def test_exec_compliance_stateless_createOnly_pid_fail(
    collected_schemas, non_compliant_rules
):
    """Test exec_compliance for stateless"""
    payload: Stateless = Stateless(schemas=collected_schemas, rules=[])
    compliance_result = exec_compliance(payload)[0]

    # Assert for non-compliant rules
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )


@pytest.mark.parametrize(
    "collected_schemas,collected_rules,non_compliant_rules,warning_rules",
    [
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/aws-verifiedpermissions-policy.json"
                        )
                    )
                ]
            ),
            [],
            {
                "verify_property_notation_for_mutable_properties": {
                    GuardRuleResult(
                        check_id="PR008",
                        message="writeOnlyProperties MUST have properties defined in the schema",
                        path="/writeOnlyProperties/1",
                    )
                },
            },
            {
                "ensure_properties_do_not_support_multitype": {
                    GuardRuleResult(
                        check_id="COM001",
                        message="each property MUST specify type",
                        path="/properties/Definition",
                    )
                },
            },
        ),
    ],
)
def test_exec_compliance_stateless_aws_verifiedpermissions_policy(
    collected_schemas, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateless"""
    payload: Stateless = Stateless(schemas=collected_schemas, rules=collected_rules)
    compliance_result = exec_compliance(payload)[0]

    # Assert for non-compliant rules
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )
    # Assert for warning rules
    for warning_rule, warning_result in warning_rules.items():
        assert warning_rule in compliance_result.warning
        assert warning_result == compliance_result.warning[warning_rule]


@pytest.mark.parametrize(
    "collected_schemas,collected_rules,non_compliant_rules,warning_rules",
    [
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-no-tagging-permission.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG012",
                        message="Resource MUST provide `permissions` if `tagging.taggable` is true",
                        path="",
                    ),
                }
            },
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG011",
                        message="Resource MUST implement Tags property if `tagging.taggable` is true",
                        path="",
                    )
                },
            },
        ),
    ],
)
def test_exec_compliance_stateless_tagging_permission_specified(
    collected_schemas, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateless"""
    payload: Stateless = Stateless(schemas=collected_schemas, rules=collected_rules)
    compliance_result = exec_compliance(payload)[0]

    # Assert for non-compliant rules
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )
    # Assert for warning rules
    for warning_rule, warning_result in warning_rules.items():
        assert warning_rule in compliance_result.warning
        assert warning_result == compliance_result.warning[warning_rule]


@pytest.mark.parametrize(
    "collected_schemas,collected_rules,non_compliant_rules",
    [
        (
            collect_schemas(
                schemas=[
                    "file:/"
                    + str(
                        Path(os.path.dirname(os.path.realpath(__file__))).joinpath(
                            "../data/schema-not-taggable-with-tags.json"
                        )
                    )
                ]
            ),
            [],
            {
                "ensure_property_tags_exists_v2": {
                    GuardRuleResult(
                        check_id="TAG016",
                        message="`tagging.taggable` MUST be true when Tagging Property is defined in the schema",
                        path="/properties/StageDescription/Tags",
                    ),
                }
            },
        ),
    ],
)
def test_exec_compliance_stateless_not_taggable_with_tags(
    collected_schemas, collected_rules, non_compliant_rules
):
    """Test exec_compliance for stateless"""
    payload: Stateless = Stateless(schemas=collected_schemas, rules=collected_rules)
    compliance_result = exec_compliance(payload)[0]

    # Assert for non-compliant rules
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )


@pytest.mark.parametrize(
    "previous_schema, current_schema, collected_rules,non_compliant_rules,warning_rules",
    [
        (
            {"primaryIdentifier": ["bar"]},
            {"primaryIdentifier": ["bar_changed", "bar_added"]},
            [],
            {
                "ensure_primary_identifier_not_changed": {
                    GuardRuleResult(
                        check_id="PID001",
                        message="primaryIdentifier cannot add more members",
                        path="/primaryIdentifier/added",
                    ),
                    GuardRuleResult(
                        check_id="PID002",
                        message="primaryIdentifier cannot remove members",
                        path="/primaryIdentifier/removed",
                    ),
                }
            },
            [],
        ),
        (
            {
                "typeName": "AWS::ARCZonalShift::ZonalAutoshiftConfiguration",
                "description": "Definition of AWS::ARCZonalShift::ZonalAutoshiftConfiguration Resource Type",
                "definitions": {
                    "ZonalAutoshiftStatus": {"type": "string", "enum": ["ENABLED"]},
                },
                "properties": {
                    "ZonalAutoshiftStatus": {
                        "$ref": "#/definitions/ZonalAutoshiftStatus"
                    },
                },
            },
            {
                "typeName": "AWS::ARCZonalShift::ZonalAutoshiftConfiguration",
                "description": "Definition of AWS::ARCZonalShift::ZonalAutoshiftConfiguration Resource Type",
                "definitions": {
                    "ZonalAutoshiftStatus": {"type": "string", "enum": ["ENABLED"]},
                },
                "properties": {
                    "ZonalAutoshiftStatus": {
                        "$ref": "#/definitions/ZonalAutoshiftStatus",
                        "dependencies": {
                            "ZonalAutoshiftStatus": ["PracticeRunConfiguration"]
                        },
                    },
                },
            },
            [],
            {},
            [],
        ),
        (
            {
                "typeName": "AWS::Test:TypeName",
                "sourceUrl": "https://github.com/aws-cloudformation/aws-cloudformation-resource-providers-connect",
                "required": ["infos"],
                "properties": {
                    "infos": {
                        "type": "array",
                        "items": {"$ref": "#/definitions/info"},
                        "insertionOrder": False,
                    }
                },
                "definitions": {
                    "level": {"type": "number", "minimum": 1.0, "maximum": 5.0},
                    "info": {
                        "type": "object",
                        "properties": {"Level": {"$ref": "#/definitions/level"}},
                    },
                },
            },
            {
                "typeName": "AWS::Test:TypeName",
                "sourceUrl": "https://github.com/aws-cloudformation/aws-cloudformation-resource-providers-connect",
                "required": ["infos"],
                "properties": {
                    "infos": {
                        "type": "array",
                        "items": {"$ref": "#/definitions/info"},
                        "insertionOrder": False,
                    }
                },
                "definitions": {
                    "level": {"type": "number", "minimum": 1, "maximum": 5},
                    "info": {
                        "type": "object",
                        "properties": {"Level": {"$ref": "#/definitions/level"}},
                    },
                },
            },
            [],
            {},
            [],
        ),
    ],
)
def test_exec_compliance_stateful(
    previous_schema, current_schema, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateful"""
    try:
        payload: Stateful = Stateful(
            previous_schema=previous_schema,
            current_schema=current_schema,
            rules=collected_rules,
        )
        compliance_result = exec_compliance(payload)[0]

        if not non_compliant_rules:
            assert not compliance_result.non_compliant

        for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
            assert non_compliant_rule in compliance_result.non_compliant
            assert (
                non_compliant_result
                == compliance_result.non_compliant[non_compliant_rule]
            )
    except NotImplementedError as e:
        assert "Stateful evaluation is not supported yet" == str(e)


def test_exec_compliance_stateful2():
    """Test exec_compliance for stateful"""
    try:
        new = {
            "tagging": {
                "taggable": True,
                "tagOnCreate": True,
                "tagUpdatable": True,
                "cloudFormationSystemTags": False,
                "tagProperty": "/properties/Tags",
                "permissions": [
                    "test:TagResource",
                    "test:UntagResource",
                    "test:ListTagsForResource",
                ],
            }
        }
        old = {}
        payload: Stateful = Stateful(
            previous_schema=old,
            current_schema=new,
        )
        compliance_result = exec_compliance(payload)[0]
        assert compliance_result.compliant == ["ensure_tagging_properties_not_removed"]
    except NotImplementedError as e:
        assert "Stateful evaluation is not supported yet" == str(e)


@pytest.mark.parametrize(
    "previous_schema, current_schema, collected_rules,non_compliant_rules,warning_rules",
    [
        (
            {
                "properties": {
                    "DeprecatedProperty": {},
                    "WriteOnlyProp": {},
                    "Name": {},
                    "Enum": {},
                    "LastName": {},
                },
                "createOnlyProperties": ["/properties/Name"],
                "writeOnlyProperties": [],
                "readOnlyProperties": [
                    "/properties/LastName",
                ],
                "primaryIdentifier": ["/properties/Name"],
            },
            {
                "properties": {
                    "WriteOnlyProp": {},
                    "Name": {},
                    "Enum": {},
                    "LastName": {},
                    "Prop": {},
                },
                "createOnlyProperties": [
                    "/properties/Name",
                    "/properties/LastName",
                ],
                "writeOnlyProperties": [
                    "/properties/WriteOnlyProp",
                ],
                "readOnlyProperties": [
                    "/properties/Name",
                ],
                "primaryIdentifier": ["/properties/LastName"],
            },
            [],
            {
                "ensure_old_property_not_removed": {
                    GuardRuleResult(
                        check_id="PR001",
                        message="Resource properties MUST NOT be removed",
                        path="/properties/removed",
                    )
                },
                "ensure_old_property_not_turned_immutable": {
                    GuardRuleResult(
                        check_id="PR002",
                        message="Only NEWLY ADDED properties can be marked as createOnlyProperties",
                        path="/createOnlyProperties/added/0",
                    )
                },
                "ensure_old_property_not_turned_writeonly": {
                    GuardRuleResult(
                        check_id="PR003",
                        message="Only NEWLY ADDED properties can be marked as writeOnlyProperties",
                        path="/writeOnlyProperties/added/0",
                    )
                },
                "ensure_old_property_not_removed_from_readonly": {
                    GuardRuleResult(
                        check_id="PR004",
                        message="Only NEWLY ADDED properties can be marked as readOnlyProperties",
                        path="/readOnlyProperties/added/0",
                    ),
                    GuardRuleResult(
                        check_id="PR005",
                        message="Resource properties MUST NOT be removed from readOnlyProperties",
                        path="/readOnlyProperties/removed",
                    ),
                },
                "ensure_primary_identifier_not_changed": {
                    GuardRuleResult(
                        check_id="PID001",
                        message="primaryIdentifier cannot add more members",
                        path="/primaryIdentifier/added",
                    ),
                    GuardRuleResult(
                        check_id="PID002",
                        message="primaryIdentifier cannot remove members",
                        path="/primaryIdentifier/removed",
                    ),
                },
            },
            [],
        ),
    ],
)
def test_exec_compliance_stateful_properties_breaking_changes(
    previous_schema, current_schema, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateful"""
    payload: Stateful = Stateful(
        previous_schema=previous_schema,
        current_schema=current_schema,
        rules=collected_rules,
    )
    compliance_result = exec_compliance(payload)[0]
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )


@pytest.mark.parametrize(
    "previous_schema, current_schema, collected_rules,non_compliant_rules,warning_rules",
    [
        (
            {
                "properties": {
                    "DeprecatedProperty": {},
                    "WriteOnlyProp": {"type": "string"},
                    "Name": {},
                    "Enum": {"type": "string", "enum": ["VALUE1"]},
                    "LastName": {"type": "string"},
                },
                "required": ["Name"],
            },
            {
                "properties": {
                    "WriteOnlyProp": {"type": "boolean"},
                    "Name": {"type": "string"},
                    "Enum": {"type": "string"},
                    "LastName": {},
                    "Prop": {},
                },
                "required": ["Name", "LastName"],
            },
            [],
            {
                "ensure_old_property_not_removed": {
                    GuardRuleResult(
                        check_id="PR001",
                        message="Resource properties MUST NOT be removed",
                        path="/properties/removed",
                    )
                },
                "ensure_no_more_required_properties": {
                    GuardRuleResult(
                        check_id="RQ001",
                        message="cannot add more REQUIRED properties",
                        path="/required/added",
                    )
                },
                "ensure_property_type_not_changed": {
                    GuardRuleResult(
                        check_id="TP001",
                        message="Only NEWLY ADDED properties can have new type added",
                        path="/type/added/0",
                    ),
                    GuardRuleResult(
                        check_id="TP002",
                        message="cannot remove TYPE from a property",
                        path="/type/removed",
                    ),
                    GuardRuleResult(
                        check_id="TP003",
                        message="cannot change TYPE of a property",
                        path="/type/changed",
                    ),
                },
                "ensure_enum_not_changed": {
                    GuardRuleResult(
                        check_id="ENM001",
                        message="CANNOT remove values from enum",
                        path="/enum/removed",
                    )
                },
            },
            [],
        ),
    ],
)
def test_exec_compliance_stateful_json_breaking_changes(
    previous_schema, current_schema, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateful"""
    payload: Stateful = Stateful(
        previous_schema=previous_schema,
        current_schema=current_schema,
        rules=collected_rules,
    )
    compliance_result = exec_compliance(payload)[0]

    assert len(non_compliant_rules.keys()) == len(
        compliance_result.non_compliant.keys()
    )

    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )


@pytest.mark.parametrize(
    "previous_schema, current_schema, collected_rules,non_compliant_rules,warning_rules",
    [
        (
            {
                "properties": {
                    "MiddleName": {
                        "type": "string",
                        "minLength": 10,
                        "maxLength": 20,
                        "pattern": "value1",
                    },
                    "LastName": {
                        "type": "string",
                    },
                    "Name": {
                        "type": "string",
                        "minLength": 10,
                        "maxLength": 20,
                        "pattern": "value1",
                    },
                    "Friends": {"type": "array", "minItems": 2, "maxItems": 3},
                    "Pets": {
                        "type": "array",
                    },
                    "Relatives": {"type": "array", "minItems": 2, "maxItems": 3},
                    "YearsOfEx": {"type": "array", "minimum": 1, "maximum": 100},
                    "Degrees": {
                        "type": "number",
                    },
                    "Age": {"type": "number", "minimum": 1, "maximum": 100},
                },
            },
            {
                "properties": {
                    "MiddleName": {
                        "type": "string",
                    },
                    "LastName": {
                        "type": "string",
                        "minLength": 10,
                        "maxLength": 20,
                        "pattern": "value1",
                    },
                    "Name": {
                        "type": "string",
                        "minLength": 11,
                        "maxLength": 19,
                        "pattern": "value2",
                    },
                    "Friends": {
                        "type": "array",
                    },
                    "Pets": {"type": "array", "minItems": 2, "maxItems": 3},
                    "Relatives": {"type": "array", "minItems": 3, "maxItems": 2},
                    "YearsOfEx": {"type": "array"},
                    "Degrees": {"type": "number", "minimum": 1, "maximum": 100},
                    "Age": {"type": "number", "minimum": 100, "maximum": 1},
                    "Prop": {},
                },
            },
            [],
            {
                "ensure_minlength_not_contracted": {
                    GuardRuleResult(
                        check_id="ML001",
                        message="cannot remove minLength from properties",
                        path="/minLength/removed",
                    ),
                    GuardRuleResult(
                        check_id="ML002",
                        message="only NEWLY ADDED properties can have additional minLength constraint",
                        path="/minLength/added/0",
                    ),
                    GuardRuleResult(
                        check_id="ML003",
                        message="new minLength value cannot exceed old value",
                        path="/minLength/changed/0/old_value",
                    ),
                },
                "ensure_maxlength_not_contracted": {
                    GuardRuleResult(
                        check_id="ML004",
                        message="cannot remove maxLength from properties",
                        path="/maxLength/removed",
                    ),
                    GuardRuleResult(
                        check_id="ML005",
                        message="only NEWLY ADDED properties can have additional maxLength constraint",
                        path="/maxLength/added/0",
                    ),
                    GuardRuleResult(
                        check_id="ML006",
                        message="new maxLength value cannot be less than the old value",
                        path="/maxLength/changed/0/old_value",
                    ),
                },
                "ensure_minitems_not_contracted": {
                    GuardRuleResult(
                        check_id="MI001",
                        message="cannot remove minItems from properties",
                        path="/minItems/removed",
                    ),
                    GuardRuleResult(
                        check_id="MI002",
                        message="only NEWLY ADDED properties can have additional minItems constraint",
                        path="/minItems/added/0",
                    ),
                    GuardRuleResult(
                        check_id="MI003",
                        message="new minItems value cannot exceed old value",
                        path="/minItems/changed/0/old_value",
                    ),
                },
                "ensure_maxitems_not_contracted": {
                    GuardRuleResult(
                        check_id="MI004",
                        message="cannot remove maxItems from properties",
                        path="/maxItems/removed",
                    ),
                    GuardRuleResult(
                        check_id="MI005",
                        message="only NEWLY ADDED properties can have additional maxItems constraint",
                        path="/maxItems/added/0",
                    ),
                    GuardRuleResult(
                        check_id="MI006",
                        message="new maxItems value cannot be less than the old value",
                        path="/maxItems/changed/0/old_value",
                    ),
                },
                "ensure_minimum_not_contracted": {
                    GuardRuleResult(
                        check_id="MI007",
                        message="cannot remove minimum from properties",
                        path="/minimum/removed",
                    ),
                    GuardRuleResult(
                        check_id="MI008",
                        message="only NEWLY ADDED properties can have additional minimum constraint",
                        path="/minimum/added/0",
                    ),
                    GuardRuleResult(
                        check_id="MI009",
                        message="new minimum value cannot exceed old value",
                        path="/minimum/changed/0/old_value",
                    ),
                },
                "ensure_maximum_not_contracted": {
                    GuardRuleResult(
                        check_id="MI010",
                        message="cannot remove maximum from properties",
                        path="/maximum/removed",
                    ),
                    GuardRuleResult(
                        check_id="MI011",
                        message="only NEWLY ADDED properties can have additional maximum constraint",
                        path="/maximum/added/0",
                    ),
                    GuardRuleResult(
                        check_id="MI012",
                        message="new maximum value cannot be less than the old value",
                        path="/maximum/changed/0/old_value",
                    ),
                },
            },
            {
                "ensure_property_string_pattern_not_changed": {
                    GuardRuleResult(
                        check_id="PAT001",
                        message="Only NEWLY ADDED properties can have new pattern added",
                        path="/pattern/added/0",
                    ),
                    GuardRuleResult(
                        check_id="PAT002",
                        message="cannot remove PATTERN from a property",
                        path="/pattern/removed",
                    ),
                    GuardRuleResult(
                        check_id="PAT003",
                        message="cannot change PATTERN of a property",
                        path="/pattern/changed",
                    ),
                },
            },
        ),
    ],
)
def test_exec_compliance_stateful_json_validation_breaking_changes(
    previous_schema, current_schema, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateful"""
    payload: Stateful = Stateful(
        previous_schema=previous_schema,
        current_schema=current_schema,
        rules=collected_rules,
    )
    compliance_result = exec_compliance(payload)[0]
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )
    for warning_rule, warning_result in warning_rules.items():
        assert warning_rule in compliance_result.warning
        assert warning_result == compliance_result.warning[warning_rule]


@pytest.mark.parametrize(
    "previous_schema, current_schema, collected_rules,non_compliant_rules,warning_rules",
    [
        (
            {
                "properties": {
                    "LastName": {
                        "type": "string",
                    },
                    "Name": {
                        "type": "string",
                    },
                },
                "createOnlyProperties": [
                    "/properties/Name",
                ],
            },
            {
                "properties": {
                    "LastName": {
                        "type": "string",
                    },
                    "Name": {
                        "type": "string",
                    },
                },
                "createOnlyProperties": [
                    "/properties/Name",
                    "/properties/LastName",
                ],
            },
            [],
            {
                "ensure_old_property_not_turned_immutable": {
                    GuardRuleResult(
                        check_id="PR002",
                        message="Only NEWLY ADDED properties can be marked as createOnlyProperties",
                        path="/createOnlyProperties/added",
                    )
                },
            },
            [],
        ),
    ],
)
def test_exec_compliance_stateful_create_only_breaking_change_with_no_properties_change(
    previous_schema, current_schema, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateful"""
    payload: Stateful = Stateful(
        previous_schema=previous_schema,
        current_schema=current_schema,
        rules=collected_rules,
    )
    compliance_result = exec_compliance(payload)[0]
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )


@pytest.mark.parametrize(
    "previous_schema, current_schema, collected_rules,non_compliant_rules,warning_rules",
    [
        (
            {
                "properties": {
                    "LastName": {
                        "type": "string",
                        "default": "Snow",
                    },
                    "Name": {
                        "type": "string",
                        "default": "Jon",
                    },
                },
            },
            {
                "properties": {
                    "LastName": {
                        "type": "string",
                        "default": "Targaryen",
                    },
                    "Name": {
                        "type": "string",
                        "default": "Jon",
                    },
                },
            },
            [],
            {
                "ensure_default_values_have_not_changed": {
                    GuardRuleResult(
                        check_id="TFDF002",
                        message="cannot change default values",
                        path="/default/changed",
                    )
                },
            },
            [],
        ),
        (
            {
                "properties": {
                    "LastName": {
                        "type": "string",
                        "default": "Snow",
                    },
                    "Name": {
                        "type": "string",
                        "default": "Jon",
                    },
                },
            },
            {
                "properties": {
                    "LastName": {
                        "type": "string",
                    },
                    "Name": {
                        "type": "string",
                        "default": "Jon",
                    },
                },
            },
            [],
            {
                "ensure_default_values_have_not_changed": {
                    GuardRuleResult(
                        check_id="TFDF001",
                        message="cannot remove default values from properties",
                        path="/default/removed",
                    )
                },
            },
            [],
        ),
    ],
)
def test_exec_compliance_stateful_default_value_breaking_change(
    previous_schema, current_schema, collected_rules, non_compliant_rules, warning_rules
):
    """Test exec_compliance for stateful"""
    payload: Stateful = Stateful(
        previous_schema=previous_schema,
        current_schema=current_schema,
        rules=collected_rules,
    )
    compliance_result = exec_compliance(payload)[0]
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert non_compliant_rule in compliance_result.non_compliant
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        )


@pytest.mark.parametrize(
    "previous_schema,current_schema,collected_rules,non_compliant_rules,warning_rules",
    [
        # Test Case: TAG100 - Tagging section removal
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {
                    "taggable": True,
                    "tagOnCreate": True,
                    "tagUpdatable": True,
                    "tagProperty": "/properties/Tags",
                },
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
            },
            [],
            {
                "ensure_tagging_properties_not_removed": {
                    GuardRuleResult(
                        check_id="TAG100",
                        message="tagging properties MUST NOT be removed from schema",
                        path="/tagging/removed",
                    )
                }
            },
            [],
        ),
        # Test Case: TAG101 - Taggable changed from true to false
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {
                    "taggable": True,
                    "tagOnCreate": True,
                    "tagProperty": "/properties/Tags",
                },
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {
                    "taggable": False,
                    "tagOnCreate": False,
                    "tagProperty": "/properties/Tags",
                },
            },
            [],
            {
                "ensure_taggable_not_changed": {
                    GuardRuleResult(
                        check_id="TAG101",
                        message="tagging.taggable MUST NOT change from true to false",
                        path="/tagging/changed/0/new_value",
                    ),
                    GuardRuleResult(
                        check_id="TAG102",
                        message="tagging.tagOnCreate MUST NOT change from true to false",
                        path="/tagging/changed/1/new_value",
                    ),
                },
            },
            [],
        ),
        # Test Case: TAG105 - Taggable changed from false to true
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {
                    "taggable": False,
                    "tagProperty": "/properties/Tags",
                },
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {
                    "taggable": True,
                    "tagProperty": "/properties/Tags",
                },
            },
            [],
            {
                "ensure_taggable_not_changed": {
                    GuardRuleResult(
                        check_id="TAG105",
                        message="tagging.taggable MUST NOT change from false to true",
                        path="/tagging/changed/0/new_value",
                    ),
                },
            },
            [],
        ),
        # Test Case: TAG105 - Taggable turned on alongside the rest of the
        # tagging metadata a taggable resource is required to declare
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {"taggable": False},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {
                    "taggable": True,
                    "tagOnCreate": True,
                    "tagUpdatable": True,
                    "cloudFormationSystemTags": True,
                    "tagProperty": "/properties/Tags",
                },
            },
            [],
            {
                "ensure_taggable_not_changed": {
                    GuardRuleResult(
                        check_id="TAG105",
                        message="tagging.taggable MUST NOT change from false to true",
                        path="/tagging/changed/0/new_value",
                    ),
                },
            },
            [],
        ),
        # Test Case: TAG100 - Taggable property removal
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {"taggable": True, "tagProperty": "/properties/Tags"},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {"tagProperty": "/properties/Tags"},
            },
            [],
            {
                "ensure_tagging_properties_not_removed": {
                    GuardRuleResult(
                        check_id="TAG100",
                        message="tagging properties MUST NOT be removed from schema",
                        path="/tagging/removed",
                    )
                }
            },
            [],
        ),
        # Test Case: TAG102 - TagProperty path changed
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {"taggable": True, "tagProperty": "/properties/Tags"},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {"taggable": True, "tagProperty": "/properties/TagList"},
            },
            [],
            {
                "ensure_taggable_not_changed": {
                    GuardRuleResult(
                        check_id="TAG104",
                        message="tagging.tagProperty MUST NOT change",
                        path="/tagging/changed/0/old_value",
                    )
                }
            },
            [],
        ),
        # Test Case: TAG100 - TagProperty removal
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {"taggable": True, "tagProperty": "/properties/Tags"},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {"taggable": True},
            },
            [],
            {
                "ensure_tagging_properties_not_removed": {
                    GuardRuleResult(
                        check_id="TAG100",
                        message="tagging properties MUST NOT be removed from schema",
                        path="/tagging/removed",
                    )
                }
            },
            [],
        ),
        # Test Case: Adding tagging metadata (should be compliant)
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "tagging": {"taggable": True, "tagProperty": "/properties/Tags"},
            },
            [],
            {},
            [],
        ),
    ],
)
def test_exec_compliance_stateful_tagging_backward_compatibility(
    previous_schema, current_schema, collected_rules, non_compliant_rules, warning_rules
):
    """Test tagging backward compatibility guard rules (TAG100-TAG105)"""
    payload: Stateful = Stateful(
        previous_schema=previous_schema,
        current_schema=current_schema,
        rules=collected_rules,
        print_diff_to_console=False,
    )
    compliance_result = exec_compliance(payload)[0]

    # If no violations expected, assert non_compliant is empty
    if not non_compliant_rules:
        assert (
            not compliance_result.non_compliant
        ), f"Expected no violations but got: {compliance_result.non_compliant}"

    # Check each expected violation
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert (
            non_compliant_rule in compliance_result.non_compliant
        ), f"Expected rule '{non_compliant_rule}' not found in violations"
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        ), f"Mismatch in violations for rule '{non_compliant_rule}'"


@pytest.mark.parametrize(
    "previous_schema,current_schema,collected_rules,non_compliant_rules,warning_rules",
    [
        # Test Case: PER101 - New permission added to an existing handler
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {"create": {"permissions": ["s3:GetObject"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "create": {"permissions": ["s3:GetObject", "kms:Decrypt"]}
                },
            },
            [],
            {
                "ensure_no_new_handler_permissions": {
                    GuardRuleResult(
                        check_id="PER101",
                        message=(
                            "non-read handlers MUST NOT require new IAM permissions "
                            "unless a new property is added: customer roles scoped "
                            "to the previous permission set will fail. To ship "
                            "intentionally, the resource owner must record an "
                            "exception for PER101"
                        ),
                        path="/handlers/added/0",
                    ),
                }
            },
            [],
        ),
        # Test Case: Removing a permission (should be compliant)
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "create": {"permissions": ["s3:GetObject", "kms:Decrypt"]}
                },
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {"create": {"permissions": ["s3:GetObject"]}},
            },
            [],
            {},
            [],
        ),
        # Test Case: PER101 - Existing action newly requested by another handler
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "create": {"permissions": ["s3:GetObject"]},
                    "update": {"permissions": ["s3:ListBucket"]},
                },
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "create": {"permissions": ["s3:GetObject"]},
                    "update": {"permissions": ["s3:ListBucket", "s3:GetObject"]},
                },
            },
            [],
            {
                "ensure_no_new_handler_permissions": {
                    GuardRuleResult(
                        check_id="PER101",
                        message=(
                            "non-read handlers MUST NOT require new IAM permissions "
                            "unless a new property is added: customer roles scoped "
                            "to the previous permission set will fail. To ship "
                            "intentionally, the resource owner must record an "
                            "exception for PER101"
                        ),
                        path="/handlers/added/0",
                    ),
                }
            },
            [],
        ),
        # Test Case: PER100 - New permission on the read handler, even with a new property
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {"read": {"permissions": ["s3:GetObject"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}, "Name": {"type": "string"}},
                "handlers": {"read": {"permissions": ["s3:GetObject", "kms:Decrypt"]}},
            },
            [],
            {
                "ensure_no_new_handler_permissions": {
                    GuardRuleResult(
                        check_id="PER100",
                        message=(
                            "read handler MUST NOT require new IAM permissions: customer roles "
                            "scoped to the previous permission set will fail. To ship "
                            "intentionally, the resource owner must record an exception for PER100"
                        ),
                        path="/handlers/added/0",
                    ),
                }
            },
            [],
        ),
        # Test Case: New permission on a non-read handler with a new property (should be compliant)
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {"create": {"permissions": ["s3:GetObject"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}, "Name": {"type": "string"}},
                "handlers": {
                    "create": {"permissions": ["s3:GetObject", "kms:Decrypt"]}
                },
            },
            [],
            {},
            [],
        ),
        # Test Case: PER100 and PER101 - New permission on read and create handlers
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "create": {"permissions": ["s3:GetObject"]},
                    "read": {"permissions": ["s3:GetObject"]},
                },
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "create": {"permissions": ["s3:GetObject", "kms:Decrypt"]},
                    "read": {"permissions": ["s3:GetObject", "kms:Decrypt"]},
                },
            },
            [],
            {
                "ensure_no_new_handler_permissions": {
                    GuardRuleResult(
                        check_id="PER101",
                        message=(
                            "non-read handlers MUST NOT require new IAM permissions "
                            "unless a new property is added: customer roles scoped "
                            "to the previous permission set will fail. To ship "
                            "intentionally, the resource owner must record an "
                            "exception for PER101"
                        ),
                        path="/handlers/added/0",
                    ),
                    GuardRuleResult(
                        check_id="PER100",
                        message=(
                            "read handler MUST NOT require new IAM permissions: customer roles "
                            "scoped to the previous permission set will fail. To ship "
                            "intentionally, the resource owner must record an exception for PER100"
                        ),
                        path="/handlers/added/1",
                    ),
                }
            },
            [],
        ),
        # Test Case: PER101 - A removed property does not exempt a new permission
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}, "Name": {"type": "string"}},
                "handlers": {"create": {"permissions": ["s3:GetObject"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "create": {"permissions": ["s3:GetObject", "kms:Decrypt"]}
                },
            },
            [],
            {
                "ensure_old_property_not_removed": {
                    GuardRuleResult(
                        check_id="PR001",
                        message="Resource properties MUST NOT be removed",
                        path="/properties/removed",
                    )
                },
                "ensure_no_new_handler_permissions": {
                    GuardRuleResult(
                        check_id="PER101",
                        message=(
                            "non-read handlers MUST NOT require new IAM permissions "
                            "unless a new property is added: customer roles scoped "
                            "to the previous permission set will fail. To ship "
                            "intentionally, the resource owner must record an "
                            "exception for PER101"
                        ),
                        path="/handlers/added/0",
                    )
                },
            },
            [],
        ),
        # Test Case: a handler key outside the provider schema is not evaluated
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {"read": {"permissions": ["s3:GetObject"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "read": {"permissions": ["s3:GetObject"]},
                    "customHandler": {"permissions": ["s3:GetObject"]},
                },
            },
            [],
            {},
            [],
        ),
        # Test Case: a new action on a handler key outside the provider schema
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "read": {"permissions": ["s3:GetObject"]},
                    "customHandler": {"permissions": ["s3:GetObject"]},
                },
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Id": {"type": "string"}},
                "handlers": {
                    "read": {"permissions": ["s3:GetObject"]},
                    "customHandler": {"permissions": ["s3:GetObject", "kms:Decrypt"]},
                },
            },
            [],
            {},
            [],
        ),
    ],
)
def test_exec_compliance_stateful_handler_permissions(
    previous_schema, current_schema, collected_rules, non_compliant_rules, warning_rules
):
    """Test handler permissions backward compatibility guard rule (PER100, PER101)"""
    payload: Stateful = Stateful(
        previous_schema=previous_schema,
        current_schema=current_schema,
        rules=collected_rules,
        print_diff_to_console=False,
    )
    compliance_result = exec_compliance(payload)[0]

    # Exactly the expected rules are violated, so an absent rule is asserted too
    expected_rules = set(non_compliant_rules)
    actual_rules = set(compliance_result.non_compliant)
    assert actual_rules == expected_rules, f"Unexpected violation set: {actual_rules}"

    # Check each expected violation
    for non_compliant_rule, non_compliant_result in non_compliant_rules.items():
        assert (
            non_compliant_rule in compliance_result.non_compliant
        ), f"Expected rule '{non_compliant_rule}' not found in violations"
        assert (
            non_compliant_result == compliance_result.non_compliant[non_compliant_rule]
        ), f"Mismatch in violations for rule '{non_compliant_rule}'"


@pytest.mark.parametrize(
    "previous_schema, current_schema, expected_non_compliant",
    [
        # enum substitution at same index triggers ENM001
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Status": {"type": "string", "enum": ["A", "B"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Status": {"type": "string", "enum": ["A", "C"]}},
            },
            {
                "ensure_enum_not_changed": {
                    GuardRuleResult(
                        check_id="ENM001",
                        message="CANNOT remove values from enum",
                        path="/enum/removed",
                    )
                }
            },
        ),
        # enum mixed removal + substitution produces a single ENM001 finding
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Status": {"type": "string", "enum": ["A", "B", "C"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Status": {"type": "string", "enum": ["A", "D"]}},
            },
            {
                "ensure_enum_not_changed": {
                    GuardRuleResult(
                        check_id="ENM001",
                        message="CANNOT remove values from enum",
                        path="/enum/removed",
                    )
                }
            },
        ),
        # enum add-only is compliant
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Status": {"type": "string", "enum": ["A", "B"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Status": {"type": "string", "enum": ["A", "B", "C"]}},
            },
            {},
        ),
        # enum reorder-only is compliant
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Status": {"type": "string", "enum": ["A", "B"]}},
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"Status": {"type": "string", "enum": ["B", "A"]}},
            },
            {},
        ),
        # required substitution at same index triggers RQ001
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"X": {"type": "string"}, "Y": {"type": "string"}},
                "required": ["X"],
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"X": {"type": "string"}, "Y": {"type": "string"}},
                "required": ["Y"],
            },
            {
                "ensure_no_more_required_properties": {
                    GuardRuleResult(
                        check_id="RQ001",
                        message="cannot add more REQUIRED properties",
                        path="/required/added",
                    )
                }
            },
        ),
        # required mixed substitution + addition produces a single RQ001 finding
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {
                    "X": {"type": "string"},
                    "Y": {"type": "string"},
                    "Z": {"type": "string"},
                },
                "required": ["X"],
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {
                    "X": {"type": "string"},
                    "Y": {"type": "string"},
                    "Z": {"type": "string"},
                },
                "required": ["Y", "Z"],
            },
            {
                "ensure_no_more_required_properties": {
                    GuardRuleResult(
                        check_id="RQ001",
                        message="cannot add more REQUIRED properties",
                        path="/required/added",
                    )
                }
            },
        ),
        # required remove-only is compliant
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"X": {"type": "string"}, "Y": {"type": "string"}},
                "required": ["X", "Y"],
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"X": {"type": "string"}, "Y": {"type": "string"}},
                "required": ["X"],
            },
            {},
        ),
        # required reorder-only is compliant
        (
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"X": {"type": "string"}, "Y": {"type": "string"}},
                "required": ["X", "Y"],
            },
            {
                "typeName": "AWS::Test::Resource",
                "properties": {"X": {"type": "string"}, "Y": {"type": "string"}},
                "required": ["Y", "X"],
            },
            {},
        ),
    ],
)
def test_exec_compliance_stateful_enum_and_required_substitutions(
    previous_schema, current_schema, expected_non_compliant
):
    """Test ENM001 and RQ001 when enum or required elements are substituted."""
    payload: Stateful = Stateful(
        previous_schema=previous_schema,
        current_schema=current_schema,
        rules=[],
        print_diff_to_console=False,
    )
    compliance_result = exec_compliance(payload)[0]
    assert compliance_result.non_compliant == expected_non_compliant
