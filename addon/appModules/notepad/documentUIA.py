# Copyright(C) 2026-2028 Abdel <abdelkrim.bensaid@gmail.com>
# Released under GPL 2
# This file is covered by the GNU General Public License.
# See the file COPYING for more details.

"""Browse mode implementation for modern Notepad document controls (RichEditD2DPT class).

Provides virtual buffer support, quick navigation, and structural inspection
specifically tailored for modern Windows 11 Notepad controls.
"""

from __future__ import annotations
import addonHandler
from collections.abc import Generator
from builtins import _ as translate  # type: ignore[attr-defined]
import re
from typing import Any, ClassVar
import browseMode
import NVDAObjects
from NVDAObjects.behaviors import (
	EditableTextWithAutoSelectDetection,
	EditableTextWithSuggestions,
)

import textInfos
import treeInterceptorHandler
import UIAHandler
import winUser
addonHandler.initTranslation()

class NotepadDocumentNodeQuickNavItem(browseMode.TextInfoQuickNavItem):
	"""Represents a single quick navigation item found within the document.

	This class encapsulates node metadata such as item type, hierarchy level,
	and visual labels formatted for screen reader presentation.
	"""

	def __init__(
		self,
		itemType: str,
		document: browseMode.BrowseModeDocumentTreeInterceptor,
		textInfo: textInfos.TextInfo,
		level: int = 0,
	) -> None:
		"""Initialize a new quick navigation item.

		@param itemType: The categorical identifier of the node (e.g., 'heading1', 'link').
		@param document: The parent tree interceptor or document instance.
		@param textInfo: The TextInfo offset positioning the node in the text.
		@param level: Optional structural depth level (used mainly for headings).
		"""
		# We explicitly assign self.level only if it is non-zero so that
		# NVDA's underlying treeview controls can distinguish hierarchically nested nodes.
		if level:
			self.level: int = level
		self.itemType: str = itemType
		super().__init__(itemType, document, textInfo)

	def isChild(self, parent: browseMode.TextInfoQuickNavItem) -> bool:
		"""Determine if this node is hierarchically a child of another node.

		@param parent: The potential parent quick navigation node.
		@return: True if this item has a higher numeric level than parent, False otherwise.
		"""
		if not isinstance(parent, NotepadDocumentNodeQuickNavItem):
			return False
		# Child evaluation relies on comparing level numbers.
		# A higher numeric level indicates deeper nesting (e.g., Level 2 is child of Level 1).
		if all(hasattr(x, "level") for x in (self, parent)):
			return self.level > parent.level
		return False

	@property
	def label(self) -> str:
		"""Extract and clean up the label text for presentation.

		@return: The cleansed, human-readable text corresponding to the node.
		"""
		rawText: str = self.textInfo.text
		if self.itemType == "heading":
			return rawText.replace("#", "").strip()
		if self.itemType == "blockQuote":
			return rawText.replace(">", "").strip()
		if self.itemType == "link":
			if "[" in rawText and "]" in rawText:
				return rawText.split("[")[1].split("]")[0]
			return rawText.strip()
		if self.itemType in ("list", "listItem"):
			# Strips leading spaces, tabs, and bullet/numbered markers
			# (*, +, -, 1.) so that the Elements List treeview displays clean textual labels,
			# while NVDA automatically handles structural indent presentation.
			return re.sub(
				r"^[ \t]*(?:[\*\+\-]|\d+\.)[ \t]+", "", rawText
			).strip()
		return rawText.strip()


class ElementsListDialog(browseMode.ElementsListDialog):
	"""Dialog displaying a categorized tree or list of structural document elements.

	Presents headings, links, block quotes, and lists retrieved via the quick navigation iterator.
	"""

	# We override ELEMENT_TYPES to register custom Markdown element types
	# (Block Quotes and Lists) alongside standard NVDA Browse Mode categories (Headings, Links).
	ELEMENT_TYPES: ClassVar[tuple[tuple[str, str], ...]] = (
		browseMode.ElementsListDialog.ELEMENT_TYPES[1],  # Headings
		browseMode.ElementsListDialog.ELEMENT_TYPES[0],  # Links
		("blockQuote", translate("block quote")),
		("list", translate("list")),
	)

	def initElementType(self, elType: str) -> None:
		"""Initialize the control state when switching element categories in the dialog.

		@param elType: The identifier string for the selected element category.
		"""
		super().initElementType(elType)
		# Disable the Activate button because plaintext document nodes
		# in Notepad cannot be interactively "activated" like HTML links; users move focus instead.
		self.activateButton.Disable()
		self.SetAffirmativeId(self.moveButton.GetId())


class NotepadDocumentNodesQuickNavIterator:
	"""Iterator providing forward and backward traversal over structural markdown nodes.

	Handles boundary expansion and multi-line grouping for lists, block quotes,
	headings, and links.
	"""

	NodeClass: ClassVar[type[NotepadDocumentNodeQuickNavItem]] = (
		NotepadDocumentNodeQuickNavItem
	)

	def __init__(
		self,
		nodeType: str,
		document: browseMode.BrowseModeDocumentTreeInterceptor,
		direction: str,
		info: textInfos.TextInfo | None,
	) -> None:
		"""Construct a quick navigation iterator.

		@param nodeType: Target structural node category.
		@param document: Associated document tree interceptor.
		@param direction: Traversal direction ('next' or 'previous').
		@param info: Starting TextInfo position, or None for document start.
		"""
		self.nodeType: str = nodeType
		self.document: browseMode.BrowseModeDocumentTreeInterceptor = document
		self.reverse: bool = direction == "previous"
		self.elementsList: bool = False
		self.marker: str = ""

		# When info is None, the iterator is being called by NVDA+F7
		# (Elements List), so we start scanning from the top of the document.
		if info:
			self.searchArea: textInfos.TextInfo = info.copy()
		else:
			self.searchArea = document.makeTextInfo(textInfos.POSITION_FIRST)
			self.elementsList = True

		self.isHeading: bool = "heading" in nodeType
		self.isLink: bool = nodeType == "link"
		self.isBlockQuote: bool = nodeType == "blockQuote"
		self.isList: bool = nodeType == "list"
		self.isListItem: bool = nodeType == "listItem"
		self.foundLevel: int = 0

		if self.isHeading:
			self.marker = "#"
			if self.nodeType[-1].isdigit():
				self.foundLevel = int(self.nodeType[-1])
		elif self.isBlockQuote:
			self.marker = "> "
		elif self.isLink:
			self.marker = r"\[[^\]]+\]"
		elif self.isList or self.isListItem:
			self.marker = r"(?:[\*\+\-]|\d+\.)"

	def prepareIteration(self) -> None:
		"""Prepare search marker constraints based on requested heading level."""
		if self.isHeading and self.foundLevel:
			self.marker = "#" * self.foundLevel

	def iterate(self) -> Generator[NotepadDocumentNodeQuickNavItem, None, None]:
		"""Yield matching structural nodes found sequentially within the text.

		Implementation note: When navigating backwards across list structures (Shift+L),
		the search engine lands on the last item of a list block. The loop below manually
		rewinds line-by-line to locate the top-most item of that list block.
		When populating the Elements List dialog (NVDA+F7), contiguous list items are
		skipped so each list block generates exactly one entry.

		@return: Generator yielding NotepadDocumentNodeQuickNavItem instances.
		"""
		self.prepareIteration()

		itemRegex: re.Pattern[str] = re.compile(
			r"^[ \t]*(?![#\s])(?:[\*\+\-]|\d+\.)[ \t]+"
		)

		# When navigating forward/backward between whole list blocks (L key),
		# we must skip past all remaining items in the current list block to reach the next/previous block.
		if self.isList and not self.elementsList:
			currentInfo: textInfos.TextInfo = self.searchArea.copy()
			currentInfo.expand(textInfos.UNIT_LINE)

			if itemRegex.search(currentInfo.text):
				if not self.reverse:
					while True:
						moved: int = self.searchArea.move(
							textInfos.UNIT_LINE, 1
						)
						if not moved:
							break
						checkInfo: textInfos.TextInfo = self.searchArea.copy()
						checkInfo.expand(textInfos.UNIT_LINE)
						if not itemRegex.search(checkInfo.text):
							break
				else:
					while True:
						checkInfo = self.searchArea.copy()
						checkInfo.expand(textInfos.UNIT_LINE)
						if not itemRegex.search(checkInfo.text):
							break
						moved = self.searchArea.move(textInfos.UNIT_LINE, -1)
						if not moved:
							break

		while self.searchArea.find(
			self.marker,
			reverse=self.reverse,
			elementsList=self.elementsList,
			isHeading=self.isHeading,
			isLink=self.isLink,
			isBlockQuote=self.isBlockQuote,
			isList=self.isList,
			isListItem=self.isListItem,
		):
			info: textInfos.TextInfo = self.searchArea.copy()
			info.expand(textInfos.UNIT_LINE)

			if self.isHeading:
				lineStr: str = info.text.strip()
				if not lineStr.startswith("#"):
					continue
				hashes: re.Match[str] | None = re.match(r"^(#+)", lineStr)
				level: int = len(hashes.group(1)) if hashes else 0
				if level == 0 or level > 6:
					continue
				if (
					not self.elementsList
					and self.foundLevel
					and level != self.foundLevel
				):
					continue
			elif self.isBlockQuote:
				level = info.text.count(">")
				if level == 0:
					continue
			elif self.isList or self.isListItem:
				# To support nested list hierarchies in the Elements List,
				# we measure leading whitespace before the list marker.
				# Tabs are normalized to 4 spaces to maintain uniform depth calculation.
				indentMatch: re.Match[str] | None = re.match(
					r"^([ \t]*)(?:[\*\+\-]|\d+\.)", info.text
				)
				if indentMatch:
					indentStr: str = indentMatch.group(1)
					normalizedIndent: int = len(indentStr.replace("\t", "    "))
					# Every 2 spaces (or tab fraction) increments structural level by 1.
					level = (normalizedIndent // 2) + 1
				else:
					level = 1
			else:
				level = 0

			# When searching backwards (Shift+L), regex search locates the LAST item
			# of a list block. This rewind loop steps line-by-line upwards to reposition the caret
			# on the FIRST bullet item of that list block.
			if self.isList and self.reverse and not self.elementsList:
				firstItemInfo: textInfos.TextInfo = info.copy()
				while True:
					prevInfo: textInfos.TextInfo = firstItemInfo.copy()
					movedPrev: int = prevInfo.move(textInfos.UNIT_LINE, -1)
					if not movedPrev:
						break
					prevInfo.expand(textInfos.UNIT_LINE)
					if itemRegex.search(prevInfo.text):
						firstItemInfo = prevInfo.copy()
					else:
						break
				info = firstItemInfo

			item: NotepadDocumentNodeQuickNavItem = self.NodeClass(
				self.nodeType, self.document, info, level
			)
			yield item

			# For NVDA+F7 (Elements List), contiguous list items are grouped
			# together under a single entry. We advance searchArea past adjacent list items.
			if self.isList and self.elementsList:
				skipInfo: textInfos.TextInfo = info.copy()
				while True:
					movedSkip: int = skipInfo.move(textInfos.UNIT_LINE, 1)
					if not movedSkip:
						break
					checkSkipInfo: textInfos.TextInfo = skipInfo.copy()
					checkSkipInfo.expand(textInfos.UNIT_LINE)
					if itemRegex.search(checkSkipInfo.text):
						self.searchArea = skipInfo.copy()
					else:
						break


class NotepadDocumentBrowseModeTextInfo(treeInterceptorHandler.RootProxyTextInfo):
	"""Custom TextInfo wrapper for UIA text patterns in browse mode.

	Translates structural regex queries into UIA range endpoints.
	"""

	def __init__(self, obj: NVDAObjects.NVDAObject, position: Any) -> None:
		"""Initialize the browse mode text range position.

		@param obj: Associated NVDA UIAutomation object.
		@param position: Requested initial text position or CARET indicator.
		"""
		if isinstance(position, NotepadDocumentUIA):
			position = textInfos.POSITION_CARET
		super().__init__(obj, position)

	def _get_focusableNVDAObjectAtStart(self) -> NVDAObjects.NVDAObject:
		"""Retrieve the focusable root object associated with this range.

		@return: The root NVDAObject instance.
		"""
		return self.obj.rootNVDAObject

	def find(
		self,
		text: str,
		caseSensitive: bool = False,
		reverse: bool = False,
		elementsList: bool = False,
		isHeading: bool = False,
		isLink: bool = False,
		isBlockQuote: bool = False,
		isList: bool = False,
		isListItem: bool = False,
	) -> bool:
		"""Perform regex pattern matching directly against the underlying UIA text range.

		Implementation note: Evaluates pattern matches relative to current range boundaries
		and translates character offsets into UIA TextPattern endpoint movements.

		@param text: Fallback literal text string or raw marker.
		@param caseSensitive: Whether match evaluation enforces case distinction.
		@param reverse: True for backward search, False for forward search.
		@param elementsList: True if called to build the Elements List dialog.
		@param isHeading: Flag requesting heading search.
		@param isLink: Flag requesting markdown link search.
		@param isBlockQuote: Flag requesting block quote search.
		@param isList: Flag requesting list block search.
		@param isListItem: Flag requesting list item search.
		@return: True if a matching range was found and positioned, False otherwise.
		"""
		info: textInfos.TextInfo = self.innerTextInfo
		tempRange: UIAHandler.IUIAutomationTextRange = info._rangeObj.Clone()
		documentRange: UIAHandler.IUIAutomationTextRange = info.obj.UIATextPattern.documentRange

		# Reverse searches slice the text range from document start up to current position,
		# allowing Python's regex engine to find the last occurrence before the caret.
		if reverse:
			tempRange.MoveEndpointByRange(
				UIAHandler.TextPatternRangeEndpoint_Start,
				documentRange,
				UIAHandler.TextPatternRangeEndpoint_Start,
			)
			inText: str = tempRange.GetText(-1)
		else:
			isAtDocumentStart: bool = (
				tempRange.CompareEndpoints(
					UIAHandler.TextPatternRangeEndpoint_Start,
					documentRange,
					UIAHandler.TextPatternRangeEndpoint_Start,
				)
				== 0
			)

			if elementsList and isAtDocumentStart:
				tempRange.MoveEndpointByRange(
					UIAHandler.TextPatternRangeEndpoint_End,
					documentRange,
					UIAHandler.TextPatternRangeEndpoint_End,
				)
			else:
				# Forward search expands past current line boundary
				# to prevent matching the item where the cursor currently resides.
				tempRange.ExpandToEnclosingUnit(UIAHandler.TextUnit_Line)
				tempRange.MoveEndpointByRange(
					UIAHandler.TextPatternRangeEndpoint_Start,
					tempRange,
					UIAHandler.TextPatternRangeEndpoint_End,
				)
				tempRange.MoveEndpointByRange(
					UIAHandler.TextPatternRangeEndpoint_End,
					documentRange,
					UIAHandler.TextPatternRangeEndpoint_End,
				)

			inText = tempRange.GetText(-1)

		if isHeading:
			pattern: str = r"(?:^|[\r\n]+)[ \t]*#+"
		elif isLink:
			pattern = r"\[[^\]]+\]"
		elif isListItem or isList:
			pattern = r"(?:^|[\r\n]+)[ \t]*(?![#\s])(?:[\*\+\-]|\d+\.)[ \t]+"
		else:
			pattern = text.replace(" ", r"[\s\t]")

		flags: int = (0 if caseSensitive else re.IGNORECASE) | re.UNICODE

		if reverse:
			matches: list[re.Match[str]] = list(
				re.finditer(pattern, inText, flags)
			)
			if not matches:
				return False
			m: re.Match[str] = matches[-1]
		else:
			searchResult: re.Match[str] | None = re.search(
				pattern, inText, flags
			)
			if not searchResult:
				return False
			m = searchResult

		# Calculate leading newlines to adjust character offset accurately
		# when translating regex match indexes into UIA TextPattern endpoint movements.
		matchStart: int = m.start()
		matchedText: str = m.group(0)
		leadingNewlines: int = len(matchedText) - len(matchedText.lstrip("\r\n"))
		actualStart: int = matchStart + leadingNewlines

		targetRange: UIAHandler.IUIAutomationTextRange = tempRange.Clone()
		targetRange.MoveEndpointByRange(
			UIAHandler.TextPatternRangeEndpoint_End,
			targetRange,
			UIAHandler.TextPatternRangeEndpoint_Start,
		)

		if actualStart > 0:
			targetRange.Move(UIAHandler.TextUnit_Character, actualStart)

		if elementsList:
			nextRange: UIAHandler.IUIAutomationTextRange = tempRange.Clone()
			nextRange.MoveEndpointByRange(
				UIAHandler.TextPatternRangeEndpoint_End,
				nextRange,
				UIAHandler.TextPatternRangeEndpoint_Start,
			)
			if m.end() > 0:
				nextRange.Move(UIAHandler.TextUnit_Character, m.end())
			self.innerTextInfo._rangeObj = nextRange
		else:
			self.innerTextInfo._rangeObj = targetRange

		return True


class NotepadDocumentTreeInterceptor(
	browseMode.BrowseModeDocumentTreeInterceptor
):
	"""Tree interceptor handling virtual buffer commands within Notepad documents."""

	ElementsListDialog: ClassVar[type[ElementsListDialog]] = ElementsListDialog
	TextInfo: ClassVar[type[NotepadDocumentBrowseModeTextInfo]] = (
		NotepadDocumentBrowseModeTextInfo
	)

	def _get_isAlive(self) -> bool:
		"""Check if the underlying target window handle remains valid.

		@return: True if the window handle exists, False otherwise.
		"""
		return winUser.isWindow(self.rootNVDAObject.windowHandle)

	def __contains__(self, obj: NVDAObjects.NVDAObject) -> bool:
		"""Determine whether an NVDAObject belongs to this tree interceptor.

		@param obj: The NVDAObject instance to verify.
		@return: True if obj matches rootNVDAObject, False otherwise.
		"""
		return obj == self.rootNVDAObject

	def _iterNodesByType(
		self,
		nodeType: str,
		direction: str = "next",
		pos: textInfos.TextInfo | None = None,
	) -> Generator[NotepadDocumentNodeQuickNavItem, None, None]:
		"""Route node iteration requests based on element category.

		@param nodeType: Requested structure type (e.g., 'heading', 'list').
		@param direction: Traversal direction ('next' or 'previous').
		@param pos: Optional starting TextInfo position.
		@return: Generator yielding matching document nodes.
		"""
		if not any(
			itemType in nodeType
			for itemType in ("heading", "link", "blockQuote", "list", "listItem")
		):
			raise NotImplementedError
		return NotepadDocumentNodesQuickNavIterator(
			nodeType, self, direction, pos
		).iterate()


class NotepadDocumentUIA(
	EditableTextWithAutoSelectDetection, EditableTextWithSuggestions
):
	"""NVDAObject behavior overlay for Notepad document controls."""

	treeInterceptorClass: ClassVar[
		type[NotepadDocumentTreeInterceptor]
	] = NotepadDocumentTreeInterceptor
	shouldCreateTreeInterceptor: ClassVar[bool] = False
