from types import SimpleNamespace

from PyQt5.QtCore import Qt

from manuskript.plugins import PluginScopeError
from story_workstation.plugin import register
from story_workstation.workstation import StoryWorkstation


def _namespace(**values):
    return SimpleNamespace(**values)


class _References:
    def complete(self, _prefix):
        return (_namespace(
            document_id="scene", title="Scene", path="Manuscript/Scene.md"
        ),)


class _Assertions:
    def assertions(self):
        return (_namespace(
            id="ledger-1",
            predicate="ledger_item",
            object=_namespace(value={"title": "Explain the bridge"}),
            qualifiers={"category": "Promise", "status": "open"},
            document_id="scene",
        ),)


class _Writer(_Assertions):
    def __init__(self):
        self.appended = []
        self.removed = []

    def append_value(self, *args, **kwargs):
        self.appended.append((args, kwargs))

    def remove(self, identifier):
        self.removed.append(identifier)
        return True


class _Timeline:
    def chronology(self):
        return (_namespace(
            subject=_namespace(kind="document", id="scene"),
            kind="exact",
            start="1914-01-01T10:00:00",
            end="1914-01-01T10:00:00",
            label="",
            related_to=None,
        ),)


class _Rules:
    def rules(self):
        return (_namespace(id="location.exclusive", label="One location"),)

    def execute(self, selected):
        assert selected == ("location.exclusive",)
        return _namespace(findings=(_namespace(
            outcome="conflict",
            rule_label="One location",
            message="Two locations overlap.",
            evidence=(_namespace(
                assertion_id="location-1", document_id="scene",
                source_start=10, source_end=20,
            ),),
        ),))


class _Query:
    def __init__(self):
        self.expression = None

    def execute(self, expression):
        self.expression = expression
        return (_namespace(scope=_namespace(value="assertion"), id="claim"),)


class _Analysis:
    def analyze(self, **_options):
        occurrence = _namespace(
            document_id="scene", source_start=0, source_end=10,
            excerpt="She shook her head.",
        )
        pattern = _namespace(
            pattern="she shook her head", count=3, occurrences=(occurrence,)
        )
        return _namespace(
            documents=(_namespace(title="Scene", word_count=100),),
            repeated_phrases=(pattern,),
            repeated_openings=(), nearby_repetitions=(),
            passive_candidates=(), filler_phrases=(),
            spelling_mixtures=(), similar_names=(),
        )


class _Workflow:
    def __init__(self):
        self.updated = []

    def passes(self):
        return (_namespace(id="continuity", label="Continuity"),)

    def documents(self):
        return (_namespace(
            document_id="scene", title="Scene",
            states={"continuity": "not-started"},
        ),)

    def set_state(self, *args):
        self.updated.append(args)


class _WorkflowReader:
    def passes(self):
        return _Workflow().passes()

    def documents(self):
        return _Workflow().documents()


class _Context:
    def __init__(self):
        self.writer = _Writer()
        self.query = _Query()
        self.workflow = _Workflow()
        self.values = {
            "references.read": _References(),
            "assertions.read": _Assertions(),
            "assertions.write": self.writer,
            "timeline.read": _Timeline(),
            "rules.execute": _Rules(),
            "query.execute": self.query,
            "analysis.prose": _Analysis(),
            "workflow.write": self.workflow,
            "workflow.read": self.workflow,
        }

    def capability(self, name):
        try:
            return self.values[name]
        except KeyError:
            raise PluginScopeError(name)


def test_plugin_registers_one_dockable_project_panel():
    api = SimpleNamespace(register_project_panel=lambda value: setattr(
        api, "contribution", value
    ))

    register(api)

    assert api.contribution.descriptor.id == (
        "manuskript.story-workstation.panel"
    )
    assert api.contribution.default_file == "workstation.json"


def test_workstation_builds_accessible_tabs_and_refreshes_evidence(qapp):
    context = _Context()
    panel = StoryWorkstation(context)

    assert panel.tabs.count() == 6
    assert panel.tabs.accessibleName() == "Story workstation tools"
    assert panel.timelineTree.topLevelItemCount() == 1
    assert panel.ledgerTree.topLevelItem(0).text(2) == "Explain the bridge"

    panel.run_rules()

    assert panel.debugTree.topLevelItem(0).text(0) == "Conflict"
    assert panel.debugTree.topLevelItem(0).childCount() == 1
    panel.close()


def test_ledger_query_prose_and_workflow_actions_stay_capability_routed(qapp):
    context = _Context()
    panel = StoryWorkstation(context)
    panel.ledgerTitle.setText("Resolve the bridge")
    panel.ledgerDocument.setCurrentIndex(0)

    assert panel.add_ledger_item()
    assert context.writer.appended[0][0][0] == "scene"
    assert context.writer.appended[0][0][2] == "ledger_item"

    panel.queryKind.setCurrentIndex(0)
    panel.queryValue.setText("possesses")
    panel.run_query()
    assert context.query.expression.predicate == "possesses"
    assert panel.queryResults.topLevelItem(0).text(1) == "claim"

    panel.queryKind.setCurrentIndex(1)
    panel.queryValue.setText("Mara")
    panel.run_query()
    assert context.query.expression.surface == "Mara"
    assert context.query.expression.entity_type == ""

    panel.queryKind.setCurrentIndex(2)
    panel.queryValue.setText("character")
    panel.run_query()
    assert context.query.expression.entity_type == "character"
    assert context.query.expression.surface == ""

    panel.run_prose_analysis()
    assert panel.proseTree.topLevelItemCount() == 2
    assert panel.proseTree.topLevelItem(1).childCount() == 1

    panel.workflowDocument.setCurrentIndex(0)
    panel.workflowPass.setCurrentIndex(0)
    panel.workflowState.setCurrentIndex(
        panel.workflowState.findData("in-progress")
    )
    assert panel.update_workflow()
    assert context.workflow.updated == [(
        "scene", "continuity", "in-progress"
    )]
    panel.close()


def test_optional_write_capabilities_degrade_to_read_only(qapp):
    context = _Context()
    del context.values["assertions.write"]
    del context.values["workflow.write"]
    context.values["workflow.read"] = _WorkflowReader()
    panel = StoryWorkstation(context)

    assert panel.assertionWriter is None
    assert not panel.add_ledger_item()
    assert not panel.update_workflow()
    assert panel.workflowTable.rowCount() == 1
    panel.ruleList.item(0).setCheckState(Qt.Checked)
    panel.close()
