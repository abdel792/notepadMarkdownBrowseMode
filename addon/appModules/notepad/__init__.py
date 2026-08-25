# Copyright(C) 2026-2028 Abdel <abdelkrim.bensaid@gmail.com>
# Released under GPL 2
# This file is covered by the GNU General Public License.
# See the file COPYING for more details.

"""NVDA appModule providing virtual buffer / browse mode support for Microsoft Notepad.

Integrates quick navigation, elements list dialogs, and text pattern search capabilities
for both legacy (IAccessible) and modern (UI Automation) Notepad controls.
"""

from __future__ import annotations
import appModuleHandler
import NVDAObjects
from .documentIAccessible import NotepadDocumentIAccessible
from .documentUIA import NotepadDocumentUIA


class AppModule(appModuleHandler.AppModule):
	"""AppModule entry point managing browse mode integration for Microsoft Notepad."""

	def chooseNVDAObjectOverlayClasses(
		self, obj: NVDAObjects.NVDAObject, clsList: list[type]
	) -> None:
		"""Inject NotepadDocument behavior class for legacy (Edit) and modern (RichEditD2DPT) Notepad controls."""

		@param obj: Target NVDAObject instance.
		@param clsList: List of candidate class overlays.
		"""
		# RichEditD2DPT is the modern UIA window class used by modern Windows 11 Notepad.
		if (
			obj.windowClassName == "RichEditD2DPT"
			and NVDAObjects.behaviors.EditableTextWithAutoSelectDetection in clsList
		):
			clsList.insert(0, NotepadDocumentUIA)

		if (
			obj.windowClassName == "Edit"
			and NVDAObjects.window.edit.Edit in clsList
		):
			clsList.insert(0, NotepadDocumentIAccessible)
