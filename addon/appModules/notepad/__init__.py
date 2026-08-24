# Copyright(C) 2026-2028 Abdel <abdelkrim.bensaid@gmail.com>
# Released under GPL 2
# This file is covered by the GNU General Public License.
# See the file COPYING for more details.

"""NVDA appModule providing virtual buffer / browse mode support for Notepad.

This module implements quick navigation, elements list dialogs, and text pattern
search capabilities specifically tailored for modern Windows Notepad (UIA).
"""

from __future__ import annotations
import appModuleHandler
import NVDAObjects
from .notepadDocumentIAccessible import NotepadDocumentIAccessible
from .notepadDocumentUIA import NotepadDocumentUIA


class AppModule(appModuleHandler.AppModule):
	"""AppModule entry point targeting modern Windows Notepad windows."""

	def chooseNVDAObjectOverlayClasses(
		self, obj: NVDAObjects.NVDAObject, clsList: list[type]
	) -> None:
		"""Inject NotepadDocument behavior class for RichEdit or Scintilla document controls.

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
