"""Register one dockable project workstation."""

from manuskript.plugins import ExtensionDescriptor, ProjectPanelContribution

from .workstation import StoryWorkstation


def register(api):
    api.register_project_panel(ProjectPanelContribution(
        descriptor=ExtensionDescriptor(
            id="manuskript.story-workstation.panel",
            name="Story Workstation",
            description=(
                "Inspect timeline, continuity evidence, structural queries, "
                "story obligations, prose measurements, and revision passes."
            ),
        ),
        widget_factory=StoryWorkstation,
        default_file="workstation.json",
    ))
