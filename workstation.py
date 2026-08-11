"""Capability-only dock widget; no core models or windows cross this file."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from manuskript.plugins import (
    AssertionsWhere,
    DocumentsReferencing,
    EntitiesWhere,
    PluginScopeError,
    StoryReferenceValue,
)


class StoryWorkstation(QWidget):
    def __init__(self, context, parent=None):
        super().__init__(parent)
        self.context = context
        self.references = context.capability("references.read")
        self.assertions = context.capability("assertions.read")
        self.timeline = context.capability("timeline.read")
        self.rules = context.capability("rules.execute")
        self.query = context.capability("query.execute")
        self.analysis = context.capability("analysis.prose")
        self.assertionWriter = self._optional("assertions.write")
        self.workflow = (
            self._optional("workflow.write")
            or self._optional("workflow.read")
        )
        self._build_ui()
        self.refresh_all()

    def _optional(self, name):
        try:
            return self.context.capability(name)
        except PluginScopeError:
            return None

    def _build_ui(self):
        self.setObjectName("storyWorkstation")
        self.setAccessibleName(self.tr("Story Workstation"))
        self.tabs = QTabWidget(self)
        self.tabs.setAccessibleName(self.tr("Story workstation tools"))
        self._build_timeline()
        self._build_debugger()
        self._build_query()
        self._build_ledger()
        self._build_prose()
        self._build_workflow()
        refresh = QPushButton(self.tr("Refresh all"), self)
        refresh.setAccessibleName(self.tr("Refresh all workstation tools"))
        refresh.clicked.connect(self.refresh_all)
        layout = QVBoxLayout(self)
        layout.addWidget(self.tabs, 1)
        layout.addWidget(refresh)

    def _page(self, label, accessible):
        page = QWidget(self.tabs)
        page.setAccessibleName(accessible)
        self.tabs.addTab(page, label)
        return page

    def _build_timeline(self):
        page = self._page(self.tr("Timeline"), self.tr("Story timeline"))
        self.timelineTree = QTreeWidget(page)
        self.timelineTree.setAccessibleName(self.tr("Chronology annotations"))
        self.timelineTree.setHeaderLabels((
            self.tr("Subject"), self.tr("Kind"), self.tr("When"),
            self.tr("Related to"),
        ))
        self.timelineTree.setRootIsDecorated(False)
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel(self.tr(
            "Narrative order stays separate; unknown chronology remains unknown."
        ), page))
        layout.addWidget(self.timelineTree, 1)

    def _build_debugger(self):
        page = self._page(
            self.tr("Debugger"), self.tr("Evidence-backed story debugger")
        )
        self.ruleList = QListWidget(page)
        self.ruleList.setAccessibleName(self.tr("Continuity rules to run"))
        self.ruleList.setMaximumHeight(145)
        self.debugTree = QTreeWidget(page)
        self.debugTree.setAccessibleName(self.tr("Continuity findings"))
        self.debugTree.setHeaderLabels((
            self.tr("Outcome"), self.tr("Rule"), self.tr("Finding"),
        ))
        run = QPushButton(self.tr("Run selected rules"), page)
        run.clicked.connect(self.run_rules)
        layout = QVBoxLayout(page)
        layout.addWidget(self.ruleList)
        layout.addWidget(run)
        layout.addWidget(self.debugTree, 1)

    def _build_query(self):
        page = self._page(
            self.tr("Query"), self.tr("Structural story query")
        )
        self.queryKind = QComboBox(page)
        self.queryKind.setAccessibleName(self.tr("Query kind"))
        self.queryKind.addItem(self.tr("Assertions by predicate"), "assertions")
        self.queryKind.addItem(self.tr("Entities by exact name"), "entities")
        self.queryKind.addItem(self.tr("Entities by type"), "entity-type")
        self.queryKind.addItem(self.tr("Documents referencing ID"), "references")
        self.queryValue = QLineEdit(page)
        self.queryValue.setAccessibleName(self.tr("Query value"))
        self.queryValue.setPlaceholderText(
            self.tr("Predicate, exact entity name/type, or stable target ID")
        )
        self.queryResults = QTreeWidget(page)
        self.queryResults.setAccessibleName(self.tr("Structural query results"))
        self.queryResults.setHeaderLabels((self.tr("Scope"), self.tr("Stable ID")))
        run = QPushButton(self.tr("Run query"), page)
        run.clicked.connect(self.run_query)
        form = QFormLayout()
        form.addRow(self.tr("&Kind:"), self.queryKind)
        form.addRow(self.tr("&Value:"), self.queryValue)
        layout = QVBoxLayout(page)
        layout.addLayout(form)
        layout.addWidget(run)
        layout.addWidget(self.queryResults, 1)

    def _build_ledger(self):
        page = self._page(self.tr("Ledger"), self.tr("Story obligation ledger"))
        self.ledgerTree = QTreeWidget(page)
        self.ledgerTree.setAccessibleName(self.tr("Story ledger items"))
        self.ledgerTree.setHeaderLabels((
            self.tr("Category"), self.tr("Status"), self.tr("Item"),
            self.tr("Document"),
        ))
        self.ledgerTree.setSelectionMode(QAbstractItemView.SingleSelection)
        self.ledgerTitle = QLineEdit(page)
        self.ledgerTitle.setAccessibleName(self.tr("Ledger item text"))
        self.ledgerCategory = QComboBox(page)
        self.ledgerCategory.setAccessibleName(self.tr("Ledger category"))
        self.ledgerCategory.addItems((
            "Promise", "Mystery", "Foreshadowing", "Object", "Debt", "Obligation"
        ))
        self.ledgerStatus = QComboBox(page)
        self.ledgerStatus.setAccessibleName(self.tr("Ledger status"))
        self.ledgerStatus.addItems(("open", "reminded", "resolved"))
        self.ledgerDocument = QComboBox(page)
        self.ledgerDocument.setAccessibleName(self.tr("Ledger source document"))
        add = QPushButton(self.tr("Add ledger item"), page)
        add.setEnabled(self.assertionWriter is not None)
        add.clicked.connect(self.add_ledger_item)
        remove = QPushButton(self.tr("Remove selected"), page)
        remove.setEnabled(self.assertionWriter is not None)
        remove.clicked.connect(self.remove_ledger_item)
        form = QFormLayout()
        form.addRow(self.tr("&Item:"), self.ledgerTitle)
        form.addRow(self.tr("&Category:"), self.ledgerCategory)
        form.addRow(self.tr("&Status:"), self.ledgerStatus)
        form.addRow(self.tr("&Document:"), self.ledgerDocument)
        actions = QHBoxLayout()
        actions.addWidget(add)
        actions.addWidget(remove)
        actions.addStretch(1)
        layout = QVBoxLayout(page)
        layout.addWidget(self.ledgerTree, 1)
        layout.addLayout(form)
        layout.addLayout(actions)

    def _build_prose(self):
        page = self._page(
            self.tr("Prose"), self.tr("Deterministic prose evidence")
        )
        self.fillerEdit = QLineEdit(page)
        self.fillerEdit.setAccessibleName(self.tr("Filler phrases"))
        self.fillerEdit.setPlaceholderText(
            self.tr("Comma-separated phrases chosen by the author")
        )
        self.proseTree = QTreeWidget(page)
        self.proseTree.setAccessibleName(self.tr("Prose analysis observations"))
        self.proseTree.setHeaderLabels((
            self.tr("Observation"), self.tr("Pattern"), self.tr("Count"),
        ))
        run = QPushButton(self.tr("Analyze prose"), page)
        run.clicked.connect(self.run_prose_analysis)
        layout = QVBoxLayout(page)
        layout.addWidget(self.fillerEdit)
        layout.addWidget(run)
        layout.addWidget(self.proseTree, 1)

    def _build_workflow(self):
        page = self._page(
            self.tr("Passes"), self.tr("Revision pass workflow")
        )
        self.workflowTable = QTableWidget(page)
        self.workflowTable.setAccessibleName(
            self.tr("Per-document revision pass states")
        )
        self.workflowTable.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.workflowDocument = QComboBox(page)
        self.workflowDocument.setAccessibleName(self.tr("Revision document"))
        self.workflowPass = QComboBox(page)
        self.workflowPass.setAccessibleName(self.tr("Revision pass"))
        self.workflowState = QComboBox(page)
        self.workflowState.setAccessibleName(self.tr("Revision pass state"))
        for value, label in (
            ("not-started", self.tr("Not started")),
            ("in-progress", self.tr("In progress")),
            ("complete", self.tr("Complete")),
            ("skipped", self.tr("Skipped")),
        ):
            self.workflowState.addItem(label, value)
        update = QPushButton(self.tr("Update pass"), page)
        update.setEnabled(
            self.workflow is not None and hasattr(self.workflow, "set_state")
        )
        update.clicked.connect(self.update_workflow)
        form = QFormLayout()
        form.addRow(self.tr("&Document:"), self.workflowDocument)
        form.addRow(self.tr("&Pass:"), self.workflowPass)
        form.addRow(self.tr("&State:"), self.workflowState)
        layout = QVBoxLayout(page)
        layout.addWidget(self.workflowTable, 1)
        layout.addLayout(form)
        layout.addWidget(update)

    def refresh_all(self):
        self.refresh_timeline()
        self.refresh_rules()
        self.refresh_ledger()
        self.refresh_workflow()

    def refresh_timeline(self):
        self.timelineTree.clear()
        for record in self.timeline.chronology():
            when = record.label or _range_text(record.start, record.end)
            related = _reference_text(record.related_to)
            self.timelineTree.addTopLevelItem(QTreeWidgetItem((
                _reference_text(record.subject), record.kind, when, related,
            )))
        self.timelineTree.resizeColumnToContents(0)
        self.timelineTree.resizeColumnToContents(1)

    def refresh_rules(self):
        checked = {
            self.ruleList.item(index).data(Qt.UserRole)
            for index in range(self.ruleList.count())
            if self.ruleList.item(index).checkState() == Qt.Checked
        }
        self.ruleList.clear()
        for rule in self.rules.rules():
            item = QListWidgetItem(rule.label)
            item.setData(Qt.UserRole, rule.id)
            item.setCheckState(
                Qt.Checked if not checked or rule.id in checked else Qt.Unchecked
            )
            self.ruleList.addItem(item)

    def run_rules(self):
        selected = tuple(
            self.ruleList.item(index).data(Qt.UserRole)
            for index in range(self.ruleList.count())
            if self.ruleList.item(index).checkState() == Qt.Checked
        )
        report = self.rules.execute(selected)
        self.debugTree.clear()
        for finding in report.findings:
            item = QTreeWidgetItem((
                finding.outcome.title(), finding.rule_label, finding.message,
            ))
            for evidence in finding.evidence:
                item.addChild(QTreeWidgetItem((
                    self.tr("Evidence"),
                    evidence.assertion_id,
                    "{} [{}:{}]".format(
                        evidence.document_id,
                        evidence.source_start,
                        evidence.source_end,
                    ),
                )))
            self.debugTree.addTopLevelItem(item)
        self.debugTree.expandAll()

    def run_query(self):
        value = self.queryValue.text().strip()
        kind = self.queryKind.currentData()
        if kind == "assertions":
            expression = AssertionsWhere(predicate=value)
        elif kind == "entities":
            expression = EntitiesWhere(surface=value)
        elif kind == "entity-type":
            expression = EntitiesWhere(entity_type=value)
        else:
            expression = DocumentsReferencing((value,))
        self.queryResults.clear()
        for result in self.query.execute(expression):
            scope = getattr(result.scope, "value", str(result.scope))
            self.queryResults.addTopLevelItem(QTreeWidgetItem((
                str(scope), result.id,
            )))

    def refresh_ledger(self):
        self.ledgerTree.clear()
        for assertion in self.assertions.assertions():
            if assertion.predicate != "ledger_item":
                continue
            value = assertion.object.value
            if not isinstance(value, dict):
                value = {"title": str(value)}
            qualifiers = dict(assertion.qualifiers)
            item = QTreeWidgetItem((
                str(qualifiers.get("category", "Obligation")),
                str(qualifiers.get("status", "open")),
                str(value.get("title", "")),
                assertion.document_id,
            ))
            item.setData(0, Qt.UserRole, assertion.id)
            self.ledgerTree.addTopLevelItem(item)
        current = self.ledgerDocument.currentData()
        self.ledgerDocument.clear()
        for suggestion in self.references.complete(""):
            self.ledgerDocument.addItem(
                "{} — {}".format(suggestion.title, suggestion.path),
                suggestion.document_id,
            )
        index = self.ledgerDocument.findData(current)
        if index >= 0:
            self.ledgerDocument.setCurrentIndex(index)

    def add_ledger_item(self):
        title = self.ledgerTitle.text().strip()
        document_id = self.ledgerDocument.currentData()
        if self.assertionWriter is None or not title or not document_id:
            return False
        self.assertionWriter.append_value(
            document_id,
            StoryReferenceValue("document", str(document_id)),
            "ledger_item",
            {"title": title},
            qualifiers={
                "category": self.ledgerCategory.currentText(),
                "status": self.ledgerStatus.currentText(),
            },
            note="Author-created story ledger item.",
        )
        self.ledgerTitle.clear()
        self.refresh_ledger()
        return True

    def remove_ledger_item(self):
        item = self.ledgerTree.currentItem()
        if self.assertionWriter is None or item is None:
            return False
        removed = self.assertionWriter.remove(item.data(0, Qt.UserRole))
        self.refresh_ledger()
        return bool(removed)

    def run_prose_analysis(self):
        fillers = tuple(
            value.strip() for value in self.fillerEdit.text().split(",")
            if value.strip()
        )
        report = self.analysis.analyze(fillers=fillers, maximum_results=250)
        self.proseTree.clear()
        for document in report.documents:
            self.proseTree.addTopLevelItem(QTreeWidgetItem((
                self.tr("Document words"), document.title,
                str(document.word_count),
            )))
        for label, patterns in (
            (self.tr("Repeated phrase"), report.repeated_phrases),
            (self.tr("Sentence opening"), report.repeated_openings),
            (self.tr("Nearby repetition"), report.nearby_repetitions),
            (self.tr("Passive candidate"), report.passive_candidates),
            (self.tr("Author filler"), report.filler_phrases),
            (self.tr("Spelling mixture"), report.spelling_mixtures),
        ):
            for pattern in patterns:
                item = QTreeWidgetItem((label, pattern.pattern, str(pattern.count)))
                for occurrence in pattern.occurrences:
                    item.addChild(QTreeWidgetItem((
                        self.tr("Occurrence"), occurrence.excerpt,
                        occurrence.document_id,
                    )))
                self.proseTree.addTopLevelItem(item)
        for pair in report.similar_names:
            self.proseTree.addTopLevelItem(QTreeWidgetItem((
                self.tr("Similar names"),
                "{} / {}".format(pair.first, pair.second),
                "{:.0%}".format(pair.similarity),
            )))

    def refresh_workflow(self):
        self.workflowTable.clear()
        self.workflowDocument.clear()
        self.workflowPass.clear()
        if self.workflow is None:
            self.workflowTable.setRowCount(1)
            self.workflowTable.setColumnCount(1)
            self.workflowTable.setHorizontalHeaderLabels((self.tr("Status"),))
            self.workflowTable.setItem(0, 0, QTableWidgetItem(self.tr(
                "Revision passes require Project Format 2."
            )))
            return
        passes = self.workflow.passes()
        documents = self.workflow.documents()
        self.workflowTable.setColumnCount(len(passes) + 1)
        self.workflowTable.setHorizontalHeaderLabels(
            (self.tr("Document"),) + tuple(item.label for item in passes)
        )
        self.workflowTable.setRowCount(len(documents))
        for row, document in enumerate(documents):
            self.workflowTable.setItem(row, 0, QTableWidgetItem(document.title))
            self.workflowDocument.addItem(document.title, document.document_id)
            for column, revision_pass in enumerate(passes, 1):
                self.workflowTable.setItem(
                    row, column,
                    QTableWidgetItem(document.states[revision_pass.id].replace("-", " ").title()),
                )
        for revision_pass in passes:
            self.workflowPass.addItem(revision_pass.label, revision_pass.id)
        self.workflowTable.resizeColumnsToContents()

    def update_workflow(self):
        if self.workflow is None or not hasattr(self.workflow, "set_state"):
            return False
        document_id = self.workflowDocument.currentData()
        pass_id = self.workflowPass.currentData()
        if not document_id or not pass_id:
            return False
        self.workflow.set_state(
            document_id, pass_id, self.workflowState.currentData()
        )
        self.refresh_workflow()
        return True


def _reference_text(reference):
    if reference is None:
        return ""
    return "{}:{}".format(reference.kind, reference.id)


def _range_text(start, end):
    if start and end and start != end:
        return "{} — {}".format(start, end)
    return start or end or ""
