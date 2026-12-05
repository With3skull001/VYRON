from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QPushButton,
    QInputDialog, QMessageBox, QFileDialog
)
from vyron.core.profile_manager import ProfileManager


class ProfilesPage(QWidget):
    def __init__(self, rgb_page=None, virtual_page=None, mapping_page=None, settings=None):
        super().__init__()
        self.manager = ProfileManager()
        self.rgb_page = rgb_page
        self.virtual_page = virtual_page
        self.mapping_page = mapping_page
        self.settings = settings
        layout = QVBoxLayout(self)
        title = QLabel("Profiles")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        layout.addWidget(QLabel("Save and restore RGB, stick deadzone and mapping preset settings."))
        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(lambda _item: self.load_profile())
        layout.addWidget(self.list, 1)
        row = QHBoxLayout()
        for label, callback in (
            ("Save current", self.save_profile),
            ("Load selected", self.load_profile),
            ("Delete", self.delete_profile),
        ):
            button = QPushButton(label)
            button.clicked.connect(callback)
            row.addWidget(button)
        layout.addLayout(row)
        io_row = QHBoxLayout()
        export_btn = QPushButton("Export selected")
        export_btn.clicked.connect(self.export_profile)
        import_btn = QPushButton("Import profile")
        import_btn.clicked.connect(self.import_profile)
        io_row.addWidget(export_btn)
        io_row.addWidget(import_btn)
        layout.addLayout(io_row)
        self.status = QLabel("Profiles are stored locally on this PC.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.refresh()

    def _snapshot(self, name):
        rgb = self.rgb_page
        virtual = self.virtual_page
        mapping = self.mapping_page
        return {
            "version": 1,
            "name": name,
            "rgb": {
                "effect": rgb.effect.currentText() if rgb else "Static",
                "color": rgb.settings.color if rgb else "#00D9FF",
                "speed": rgb.speed.value() if rgb else 50,
                "brightness": rgb.brightness.value() if rgb else 85,
            },
            "controller": {
                "left_deadzone": virtual.left_deadzone.value() if virtual else 8,
                "right_deadzone": virtual.right_deadzone.value() if virtual else 8,
            },
            "mapping": mapping.get_mapping_config() if mapping else {"preset": "Default"},
        }

    def refresh(self, select_name=None):
        self.list.clear()
        self.list.addItems(self.manager.list_profiles())
        if select_name:
            matches = self.list.findItems(
                str(select_name), Qt.MatchFlag.MatchExactly
            )
            if matches:
                self.list.setCurrentItem(matches[0])

    def _resolve_name_conflict(self, name):
        """Return (chosen_name, overwrite); None means the user cancelled."""
        existing = self.manager.existing_name(name)
        if existing is None:
            return self.manager.validate({**self._snapshot(name), "name": name})["name"], False

        numbered = self.manager.next_available_name(existing)
        box = QMessageBox(self)
        box.setWindowTitle("Profile already exists")
        box.setIcon(QMessageBox.Icon.Question)
        box.setText(f"A profile named '{existing}' already exists.")
        box.setInformativeText("Do you want to overwrite it or save a separate copy?")
        overwrite_button = box.addButton("Overwrite", QMessageBox.ButtonRole.AcceptRole)
        copy_button = box.addButton(f"Save as '{numbered}'", QMessageBox.ButtonRole.ActionRole)
        cancel_button = box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(copy_button)
        box.exec()
        clicked = box.clickedButton()
        if clicked is overwrite_button:
            return existing, True
        if clicked is copy_button:
            return numbered, False
        return None

    def save_profile(self):
        name, ok = QInputDialog.getText(self, "Save profile", "Profile name:")
        if not ok or not name.strip():
            return
        try:
            normalized = self.manager.validate({**self._snapshot(name.strip()), "name": name.strip()})["name"]
            decision = self._resolve_name_conflict(normalized)
            if decision is None:
                return
            chosen_name, overwrite = decision
            saved = self.manager.save(self._snapshot(chosen_name), overwrite=overwrite)
            self.refresh(saved.stem)
            self.status.setText(f"Profile '{saved.stem}' saved.")
        except Exception as exc:
            QMessageBox.warning(self, "Profile error", str(exc))

    def load_profile(self):
        item = self.list.currentItem()
        if not item:
            self.status.setText("Select a profile first.")
            return
        try:
            data = self.manager.load(item.text())
            rgb = data["rgb"]
            if self.rgb_page:
                self.rgb_page.effect.setCurrentText(rgb["effect"])
                self.rgb_page.settings.color = rgb["color"]
                self.rgb_page.speed.setValue(rgb["speed"])
                self.rgb_page.brightness.setValue(rgb["brightness"])
                self.rgb_page._refresh_preview()
                # Apply after all profile widget values and dependent signals settle.
                QTimer.singleShot(0, self.rgb_page.apply_current_settings)
            controller = data["controller"]
            if self.virtual_page:
                self.virtual_page.left_deadzone.setValue(controller["left_deadzone"])
                self.virtual_page.right_deadzone.setValue(controller["right_deadzone"])
            if self.mapping_page:
                self.mapping_page.set_mapping_config(data["mapping"])
            if self.settings is not None:
                self.settings.set("last_active_profile", item.text())
            self.status.setText(f"Profile '{item.text()}' loaded.")
        except Exception as exc:
            QMessageBox.warning(self, "Profile error", str(exc))

    def delete_profile(self):
        item = self.list.currentItem()
        if not item:
            return
        name = item.text()
        answer = QMessageBox.question(self, "Delete profile", f"Delete '{name}'?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.manager.delete(name)
            if self.settings is not None and self.settings.get("last_active_profile") == name:
                self.settings.set("last_active_profile", None)
            self.refresh()
            self.status.setText(f"Profile '{name}' deleted.")
        except Exception as exc:
            QMessageBox.warning(self, "Profile error", str(exc))

    def export_profile(self):
        item = self.list.currentItem()
        if not item:
            self.status.setText("Select a profile first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export profile", f"{item.text()}.vyron.json", "VYRON profiles (*.vyron.json *.json)")
        if not path:
            return
        try:
            self.manager.export_to(item.text(), path)
            self.status.setText(f"Profile exported to {path}")
        except Exception as exc:
            QMessageBox.warning(self, "Export error", str(exc))

    def import_profile(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import profile", "", "VYRON profiles (*.vyron.json *.json)")
        if not path:
            return
        try:
            import json
            from pathlib import Path
            incoming = json.loads(Path(path).read_text(encoding="utf-8"))
            incoming_name = self.manager.validate(incoming)["name"]
            decision = self._resolve_name_conflict(incoming_name)
            if decision is None:
                return
            chosen_name, overwrite = decision
            saved = self.manager.import_from(path, overwrite=overwrite, name=chosen_name)
            self.refresh(saved.stem)
            self.status.setText(f"Profile '{saved.stem}' imported.")
        except Exception as exc:
            QMessageBox.warning(self, "Import error", str(exc))
