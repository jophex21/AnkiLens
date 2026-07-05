from __future__ import annotations

import json
from html import escape

try:
    from .anki_browser import browser_search_for_cards
    from .debrief import Debrief, LlmDebriefSummary
except ImportError:
    from anki_browser import browser_search_for_cards
    from debrief import Debrief, LlmDebriefSummary


DECK_SCOPE_MESSAGE_PREFIX = "ankilens:deck:"
LOOKBACK_SCOPE_MESSAGE_PREFIX = "ankilens:lookback:"
BROWSE_SEARCH_MESSAGE_PREFIX = "ankilens:browse:"
COPY_TEXT_MESSAGE_PREFIX = "ankilens:copy:"
JOIN_ALPHA_MESSAGE = "ankilens:join-alpha"
BACK_MESSAGE = "ankilens:back"
ALPHA_FORM_URL = "https://forms.gle/ZDpPFTfQBCoAShb28"
CARD_IMPROVEMENTS_PLACEHOLDER = "The missed cards checked look okay for now."
DEFAULT_ASSET_BASE_URL = "/_addons/ankilens/assets"
LOGO_FILENAME = "ankilens-dino-logo.png"
MAGNIFIER_FILENAME = "ankilens-magnifier.png"


def debrief_page_html(
    debrief: Debrief,
    *,
    lookback_days: int,
    lookback_options: tuple[int, ...] = (7, 30, 90),
    deck_options: tuple[str, ...] = (),
    selected_deck: str | None = None,
    deck_label: str | None = None,
    llm_enabled: bool = True,
    api_key_configured: bool = True,
    asset_base_url: str = DEFAULT_ASSET_BASE_URL,
) -> str:
    grounding = grounding_text(deck_label or selected_deck, lookback_days)
    logo_url = _asset_url(asset_base_url, LOGO_FILENAME)
    llm_summary = (
        llm_summary_html(debrief.llm_summary, debrief.evidence, grounding=grounding)
        if debrief.llm_summary
        else _llm_loading_html(debrief.evidence, grounding=grounding, asset_base_url=asset_base_url) if llm_enabled and api_key_configured else _api_key_setup_html(debrief.evidence, grounding=grounding) if llm_enabled else _llm_disabled_html(debrief.evidence, grounding=grounding)
    )
    sections = [f'<div id="ankilens-llm-summary">{llm_summary}</div>']
    return f"""
<style>
  body {{
    background: #f5f6f8;
    color: #202124;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    margin: 0;
  }}
  .ankilens-page {{
    box-sizing: border-box;
    margin: 0 auto;
    max-width: 880px;
    padding: 30px 24px 48px;
  }}
  .ankilens-page h1 {{
    font-size: 28px;
    line-height: 1.15;
    margin: 0;
  }}
  .ankilens-brand {{
    align-items: center;
    display: flex;
    gap: 8px;
  }}
  .ankilens-back-link {{
    color: #5f6368;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    margin-bottom: 8px;
  }}
  .ankilens-back-link:hover {{
    color: #202124;
    text-decoration: underline;
  }}
  .ankilens-logo {{
    flex: 0 0 auto;
    height: 36px;
    width: 36px;
  }}
  .ankilens-title-row {{
    align-items: center;
    display: flex;
    gap: 8px;
  }}
  .ankilens-alpha-badge {{
    background: #fff1bf;
    border: 1px solid #f5d876;
    border-radius: 999px;
    color: #7a5a00;
    font-size: 11px;
    font-weight: 650;
    line-height: 1;
    padding: 4px 8px;
  }}
  .ankilens-header {{
    align-items: end;
    display: grid;
    gap: 18px;
    grid-template-columns: minmax(0, 1fr) minmax(300px, 430px);
    margin-bottom: 18px;
  }}
  .ankilens-filters {{
    display: grid;
    gap: 10px;
    grid-template-columns: minmax(180px, 1fr) 132px;
  }}
  .ankilens-filter label {{
    color: #5f6368;
    display: block;
    font-size: 12px;
    font-weight: 650;
    margin-bottom: 5px;
  }}
  .ankilens-deck-picker,
  .ankilens-menu-picker {{
    position: relative;
  }}
  .ankilens-deck-picker summary,
  .ankilens-menu-picker summary {{
    background: #ffffff;
    border: 1px solid #dadce0;
    border-radius: 6px;
    box-sizing: border-box;
    color: #202124;
    cursor: pointer;
    font-size: 13px;
    line-height: 1.35;
    list-style: none;
    min-height: 36px;
    overflow: hidden;
    padding: 8px 30px 8px 10px;
    position: relative;
    text-overflow: ellipsis;
    transition: border-color 120ms ease, box-shadow 120ms ease;
    white-space: nowrap;
    width: 100%;
  }}
  .ankilens-deck-picker summary:hover,
  .ankilens-menu-picker summary:hover {{
    border-color: #c6cacf;
  }}
  .ankilens-deck-picker summary:focus-visible,
  .ankilens-menu-picker summary:focus-visible {{
    border-color: #5f6368;
    box-shadow: 0 0 0 2px rgba(95, 99, 104, 0.14);
    outline: none;
  }}
  .ankilens-deck-picker summary::-webkit-details-marker,
  .ankilens-menu-picker summary::-webkit-details-marker {{
    display: none;
  }}
  .ankilens-deck-picker summary::after,
  .ankilens-menu-picker summary::after {{
    content: "";
    border-color: #3c4043 transparent transparent;
    border-style: solid;
    border-width: 5px 4px 0;
    position: absolute;
    right: 11px;
    top: 16px;
  }}
  .ankilens-deck-picker[open] summary::after,
  .ankilens-menu-picker[open] summary::after {{
    border-color: transparent transparent #3c4043;
    border-width: 0 4px 5px;
  }}
  .ankilens-deck-options,
  .ankilens-menu-options {{
    background: #ffffff;
    border: 1px solid #dadce0;
    border-radius: 6px;
    box-shadow: 0 6px 18px rgba(60, 64, 67, 0.14);
    box-sizing: border-box;
    left: 0;
    margin-top: 4px;
    max-height: 220px;
    overflow-y: auto;
    padding: 0;
    position: absolute;
    right: 0;
    z-index: 2;
  }}
  .ankilens-menu-options {{
    max-height: none;
  }}
  .ankilens-deck-option,
  .ankilens-menu-option {{
    -webkit-appearance: none;
    appearance: none;
    background: transparent !important;
    border: 0 !important;
    border-radius: 0 !important;
    box-sizing: border-box;
    box-shadow: none !important;
    color: #202124;
    cursor: pointer;
    display: block;
    font: inherit;
    font-size: 12px;
    height: 34px;
    line-height: 1.35;
    margin: 0;
    min-height: 34px;
    outline: none !important;
    overflow: hidden;
    padding: 7px 10px;
    text-align: left;
    text-overflow: ellipsis;
    white-space: nowrap;
    width: 100%;
  }}
  .ankilens-deck-option:hover,
  .ankilens-menu-option:hover {{
    background: #f1f3f4 !important;
    border: 0 !important;
    box-shadow: none !important;
    outline: none !important;
  }}
  .ankilens-deck-option.selected,
  .ankilens-menu-option.selected {{
    background: #edf4ff !important;
    border: 0 !important;
    box-shadow: none !important;
    color: #174ea6;
    font-weight: 400;
    outline: none !important;
  }}
  .ankilens-deck-option:focus,
  .ankilens-deck-option:focus-visible,
  .ankilens-deck-option:active,
  .ankilens-menu-option:focus {{
    background: #f1f3f4 !important;
    border: 0 !important;
    box-shadow: none !important;
    outline: none !important;
  }}
  .ankilens-menu-option:focus-visible,
  .ankilens-menu-option:active {{
    background: #f1f3f4 !important;
    border: 0 !important;
    box-shadow: none !important;
    outline: none !important;
  }}
  .ankilens-deck-option:first-child,
  .ankilens-menu-option:first-child {{
    border-radius: 5px 5px 0 0 !important;
  }}
  .ankilens-deck-option:last-child,
  .ankilens-menu-option:last-child {{
    border-radius: 0 0 5px 5px !important;
  }}
  @media (max-width: 680px) {{
    .ankilens-header {{
      align-items: stretch;
      grid-template-columns: 1fr;
    }}
    .ankilens-filters {{
      grid-template-columns: 1fr;
    }}
  }}
  .ankilens-stack {{
    display: grid;
    gap: 14px;
  }}
  .ankilens-card {{
    background: #ffffff;
    border: 1px solid #dadce0;
    border-radius: 7px;
    box-sizing: border-box;
    padding: 18px 20px;
  }}
  .ankilens-card.primary {{
    padding: 20px 22px;
  }}
  .ankilens-card h2 {{
    font-size: 19px;
    line-height: 1.2;
    margin: 0 0 9px;
  }}
  .ankilens-card.primary h2 {{
    font-size: 22px;
  }}
  .ankilens-card p {{
    color: #202124;
    font-size: 13px;
    line-height: 1.38;
  }}
  .ankilens-insight-body {{
    max-width: 760px;
  }}
  .ankilens-evidence {{
    border-bottom: 1px solid #e8eaed;
    color: #202124;
    font-size: 13px;
    line-height: 1.4;
    margin: 0 0 18px;
    padding-bottom: 13px;
  }}
  .ankilens-evidence-item {{
    background: #f5f6f8;
    border: 1px solid #e8eaed;
    border-radius: 4px;
    color: #3c4043;
    font-size: 12px;
    font-weight: 650;
    line-height: 1.25;
    padding: 5px 7px;
  }}
  .ankilens-insight-section {{
    margin: 0;
    padding: 0 0 17px;
  }}
  .ankilens-insight-section + .ankilens-insight-section {{
    border-top: 1px solid #e8eaed;
    padding-top: 16px;
  }}
  .ankilens-insight-section:last-of-type {{
    padding-bottom: 0;
  }}
  .ankilens-insight-section h3 {{
    border-radius: 4px;
    display: inline-block;
    font-size: 13px;
    font-weight: 750;
    line-height: 1.25;
    margin: 0 0 9px;
    padding: 2px 6px;
  }}
  .ankilens-insight-section.good h3 {{
    background: #e9f5ee;
    color: #276749;
  }}
  .ankilens-insight-section.improve h3 {{
    background: #fff3bf;
    color: #6b5200;
  }}
  .ankilens-insight-section.study h3 {{
    background: #e8f0fe;
    color: #1a4f8b;
  }}
  .ankilens-recommendations {{
    color: #202124;
    font-size: 13px;
    line-height: 1.45;
    margin: 0;
    padding-left: 18px;
  }}
  .ankilens-recommendations li {{
    margin: 0 0 10px;
    padding-left: 2px;
  }}
  .ankilens-recommendations li::marker {{
    color: #5f6368;
  }}
  .ankilens-recommendations li:last-child {{
    margin-bottom: 0;
  }}
  .ankilens-action {{
    color: #5f6368;
    display: block;
    font-size: 12px;
    line-height: 1.35;
    margin-top: 3px;
  }}
  .ankilens-insight-actions {{
    border-top: 1px solid #e8eaed;
    margin-top: 17px;
    padding-top: 14px;
  }}
  .ankilens-action-button {{
    background: transparent;
    color: #3c4043;
    cursor: pointer;
    font-size: 12px;
    font-weight: 500;
    line-height: 1.35;
    text-decoration: underline;
    text-underline-offset: 2px;
  }}
  .ankilens-action-button:focus {{
    outline: 1px solid #9aa0a6;
    outline-offset: 2px;
  }}
  .ankilens-action-button:hover {{
    color: #202124;
  }}
  .ankilens-secondary-text {{
    color: #5f6368;
    font-size: 12px;
    line-height: 1.4;
    margin: 0;
  }}
  .ankilens-loading {{
    align-items: center;
    color: #5f6368;
    display: flex;
    font-size: 13px;
    gap: 7px;
    line-height: 1.4;
    margin: 0;
  }}
  .ankilens-loading-lens {{
    box-sizing: border-box;
    display: inline-block;
    flex: 0 0 auto;
    height: 19px;
    margin-left: 0;
    object-fit: contain;
    position: relative;
    transform: translateX(-3px) rotate(-12deg);
    width: 19px;
    animation: ankilens-loading-lens 950ms ease-in-out infinite alternate;
  }}
  @keyframes ankilens-loading-lens {{
    from {{
      transform: translateX(-3px) translateY(1px) rotate(-18deg);
    }}
    to {{
      transform: translateX(7px) translateY(-1px) rotate(8deg);
    }}
  }}
  @media (prefers-color-scheme: dark) {{
    body {{
      background: #202124;
      color: #e8eaed;
    }}
    .ankilens-back-link {{
      color: #bdc1c6;
    }}
    .ankilens-back-link:hover {{
      color: #e8eaed;
    }}
    .ankilens-filter label,
    .ankilens-insight-context,
    .ankilens-action {{
      color: #bdc1c6;
    }}
    .ankilens-deck-picker summary,
    .ankilens-menu-picker summary,
    .ankilens-deck-options,
    .ankilens-menu-options,
    .ankilens-card {{
      background: #2b2c2f;
      border-color: #3c4043;
      color: #e8eaed;
    }}
    .ankilens-deck-picker summary::after,
    .ankilens-menu-picker summary::after {{
      border-color: #e8eaed transparent transparent;
    }}
    .ankilens-deck-picker[open] summary::after,
    .ankilens-menu-picker[open] summary::after {{
      border-color: transparent transparent #e8eaed;
    }}
    .ankilens-deck-option,
    .ankilens-menu-option {{
      color: #e8eaed;
    }}
    .ankilens-deck-option:hover,
    .ankilens-menu-option:hover {{
      background: #3c4043;
    }}
    .ankilens-deck-option.selected,
    .ankilens-menu-option.selected {{
      background: #1f2f46;
      color: #aecbfa;
      font-weight: 400;
    }}
    .ankilens-action-button {{
      color: #e8eaed;
    }}
    .ankilens-alpha-badge {{
      background: #3e341c;
      border-color: #6b5200;
      color: #f2d982;
    }}
    .ankilens-secondary-text {{
      color: #bdc1c6;
    }}
    .ankilens-loading {{
      color: #bdc1c6;
    }}
    .ankilens-evidence,
    .ankilens-insight-section + .ankilens-insight-section,
    .ankilens-insight-actions {{
      border-color: #3c4043;
    }}
    .ankilens-evidence-item {{
      background: #202124;
      border-color: #3c4043;
      color: #bdc1c6;
    }}
    .ankilens-evidence {{
      color: #e8eaed;
    }}
    .ankilens-card p,
    .ankilens-recommendations {{
      color: #e8eaed;
    }}
    .ankilens-insight-section.good h3 {{
      background: #1f3a2d;
      color: #b9e3c8;
    }}
    .ankilens-insight-section.improve h3 {{
      background: #3e341c;
      color: #f2d982;
    }}
    .ankilens-insight-section.study h3 {{
      background: #1f2f46;
      color: #aecbfa;
    }}
  }}
</style>
<script>
  window.ankilensSetLlmSummary = function(html) {{
    const target = document.getElementById("ankilens-llm-summary");
    if (target) {{
      target.innerHTML = html;
    }}
  }};
  document.addEventListener("click", function(event) {{
    const openPicker = event.target.closest(".ankilens-deck-picker, .ankilens-menu-picker");
    document.querySelectorAll(".ankilens-deck-picker[open], .ankilens-menu-picker[open]").forEach(function(picker) {{
      if (picker !== openPicker) {{
        picker.removeAttribute("open");
      }}
    }});
  }});
  document.addEventListener("click", function(event) {{
    const button = event.target.closest("[data-ankilens-browse-query]");
    if (!button) {{
      return;
    }}
    event.preventDefault();
    pycmd("{BROWSE_SEARCH_MESSAGE_PREFIX}" + encodeURIComponent(button.dataset.ankilensBrowseQuery));
  }});
  document.addEventListener("click", function(event) {{
    const button = event.target.closest("[data-ankilens-copy-text]");
    if (!button) {{
      return;
    }}
    event.preventDefault();
    pycmd("{COPY_TEXT_MESSAGE_PREFIX}" + encodeURIComponent(button.dataset.ankilensCopyText));
  }});
</script>
<main class="ankilens-page">
  <a href="#" class="ankilens-back-link" onclick="event.preventDefault(); pycmd('{BACK_MESSAGE}')">&larr; Back to Anki</a>
  <header class="ankilens-header">
    <div>
      <div class="ankilens-brand">
        <h1>{escape(debrief_title())}</h1>
        <img class="ankilens-logo" src="{escape(logo_url, quote=True)}" alt="" aria-hidden="true">
        <span class="ankilens-alpha-badge">Alpha</span>
      </div>
    </div>
      {_filters_html(deck_options, selected_deck, lookback_options, lookback_days)}
  </header>
  <section class="ankilens-stack">
    {"".join(sections)}
  </section>
</main>
"""


def llm_summary_html(summary: LlmDebriefSummary, evidence=None, *, grounding: str = "") -> str:
    checked_count = len(_unique_card_ids(summary.action_card_ids))
    return _panel_html(
        "",
        f'<div class="ankilens-insight-body">{_insight_context_html(evidence, checked_count=checked_count)}{_insight_rows_html(summary, evidence)}</div>',
        primary=True,
    )


def llm_summary_update_js(summary: LlmDebriefSummary, evidence=None, *, grounding: str = "") -> str:
    return f"window.ankilensSetLlmSummary({json.dumps(llm_summary_html(summary, evidence, grounding=grounding))});"


def llm_summary_status_update_js(message: str, evidence=None, *, grounding: str = "") -> str:
    return f"window.ankilensSetLlmSummary({json.dumps(_llm_status_html(message, evidence, grounding=grounding))});"


def _filters_html(
    deck_options: tuple[str, ...],
    selected_deck: str | None,
    lookback_options: tuple[int, ...],
    selected_lookback_days: int,
) -> str:
    deck_selector = _deck_selector_html(deck_options, selected_deck)
    lookback_selector = _lookback_selector_html(lookback_options, selected_lookback_days)
    if not deck_selector and not lookback_selector:
        return ""
    return f'<div class="ankilens-filters">{deck_selector}{lookback_selector}</div>'


def _deck_selector_html(deck_options: tuple[str, ...], selected_deck: str | None) -> str:
    if not deck_options:
        return ""
    selected_label = _deck_display_label(selected_deck or deck_options[0])
    options = []
    for deck in deck_options:
        selected = " selected" if deck == selected_deck else ""
        aria_current = ' aria-current="true"' if deck == selected_deck else ""
        deck_js = json.dumps(deck)
        options.append(
            f'<button type="button" class="ankilens-deck-option{selected}"{aria_current} '
            f"onclick=\"this.closest('details').removeAttribute('open'); pycmd('{DECK_SCOPE_MESSAGE_PREFIX}' + encodeURIComponent({escape(deck_js, quote=True)}))\">"
            f"{escape(_deck_display_label(deck))}</button>"
        )
    return f"""
<div class="ankilens-filter">
  <label id="ankilens-deck-label">Deck</label>
  <details class="ankilens-deck-picker">
    <summary aria-labelledby="ankilens-deck-label">{escape(selected_label)}</summary>
    <div class="ankilens-deck-options" role="listbox" aria-label="Deck">
    {"".join(options)}
    </div>
  </details>
</div>
"""


def _lookback_selector_html(lookback_options: tuple[int, ...], selected_lookback_days: int) -> str:
    selected_label = f"{selected_lookback_days} days"
    options = []
    for days in lookback_options:
        selected = " selected" if days == selected_lookback_days else ""
        aria_current = ' aria-current="true"' if days == selected_lookback_days else ""
        label = f"{days} days"
        options.append(
            f'<button type="button" class="ankilens-menu-option{selected}"{aria_current} '
            f"onclick=\"this.closest('details').removeAttribute('open'); pycmd('{LOOKBACK_SCOPE_MESSAGE_PREFIX}' + encodeURIComponent('{days}'))\">"
            f"{escape(label)}</button>"
        )
    return f"""
<div class="ankilens-filter">
  <label id="ankilens-lookback-label">Time window</label>
  <details class="ankilens-menu-picker">
    <summary aria-labelledby="ankilens-lookback-label">{escape(selected_label)}</summary>
    <div class="ankilens-menu-options" role="listbox" aria-label="Time window">
    {"".join(options)}
    </div>
  </details>
</div>
"""


def _panel_html(title: str, body: str, *, primary: bool = False) -> str:
    primary_class = " primary" if primary else ""
    title_html = f"<h2>{escape(title)}</h2>" if title else ""
    return f'<article class="ankilens-card{primary_class}">{title_html}{body}</article>'


def _paragraph(text: str) -> str:
    return f"<p>{escape(text)}</p>"


def _insight_context_html(evidence, *, checked_count: int = 0) -> str:
    if evidence is None:
        return ""
    review_text = _count_label(evidence.reviews, "review", "reviews")
    if checked_count and evidence.missed_cards and checked_count < evidence.missed_cards:
        card_text = f"the top {_count_label(checked_count, 'missed card', 'missed cards')}"
    elif checked_count:
        card_text = _count_label(checked_count, "missed card", "missed cards")
    elif evidence.missed_cards:
        card_text = _count_label(evidence.missed_cards, "missed card", "missed cards")
    else:
        card_text = "recent missed cards"
    return f'<p class="ankilens-evidence">Based on {escape(review_text)} and {escape(card_text)}:</p>'


def _insight_rows_html(summary: LlmDebriefSummary, evidence=None) -> str:
    sections = []
    if summary.card_improvements:
        sections.append(
            _improvement_section_html(
                "Card improvements",
                summary.card_improvements,
                section_class="improve",
                section_action=_browse_action_html(summary.action_card_ids, label="Open cards to improve in Browse"),
            )
        )
    else:
        sections.append(_bullet_section_html("Card improvements", (CARD_IMPROVEMENTS_PLACEHOLDER,), section_class="improve"))
    if summary.study_suggestions:
        sections.append(
            _improvement_section_html(
                "Topics to revisit",
                summary.study_suggestions,
                section_class="study",
                section_action=_copy_action_html(
                    _study_steps_text(summary.study_suggestions),
                    label="Copy study steps",
                ),
            )
        )
    return "".join(sections)


def _bullet_section_html(title: str, items: tuple[str, ...], *, section_class: str = "good") -> str:
    item_html = "".join(f"<li>{escape(item)}</li>" for item in items)
    return f'<section class="ankilens-insight-section {escape(section_class, quote=True)}"><h3>{escape(title)}</h3><ul class="ankilens-recommendations">{item_html}</ul></section>'


def _improvement_section_html(title: str, items, *, section_class: str = "improve", section_action: str = "") -> str:
    item_html = "".join(
        f"<li>{escape(item.insight)} <span class=\"ankilens-action\">Try: {escape(item.action)}</span></li>"
        for item in tuple(items)[:2]
    )
    return (
        f'<section class="ankilens-insight-section {escape(section_class, quote=True)}">'
        f"<h3>{escape(title)}</h3>"
        f'<ul class="ankilens-recommendations">{item_html}</ul>'
        f"{section_action}"
        "</section>"
    )


def _browse_action_html(card_ids: tuple[int, ...], *, label: str) -> str:
    card_ids = _unique_card_ids(card_ids)
    query = _card_search_query(card_ids)
    if not query:
        return ""
    return (
        '<div class="ankilens-insight-actions">'
        f'<a href="#" class="ankilens-action-button" data-ankilens-browse-query="{escape(query, quote=True)}">'
        f"{escape(label)}"
        "</a>"
        "</div>"
    )


def _copy_action_html(text: str, *, label: str) -> str:
    if not text:
        return ""
    return (
        '<div class="ankilens-insight-actions">'
        f'<a href="#" class="ankilens-action-button" data-ankilens-copy-text="{escape(text, quote=True)}">'
        f"{escape(label)}"
        "</a>"
        "</div>"
    )


def _study_steps_text(items) -> str:
    actions = [item.action.strip() for item in tuple(items)[:2] if item.action.strip()]
    return "\n".join(f"- {action}" for action in actions)


def _card_search_query(card_ids: tuple[int, ...]) -> str:
    return browser_search_for_cards(card_ids)


def _unique_card_ids(card_ids: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(dict.fromkeys(card_id for card_id in card_ids if card_id))


def _count_label(count: int, singular: str, plural: str) -> str:
    return f"{count} {singular if count == 1 else plural}"


def _asset_url(base_url: str, filename: str) -> str:
    return f"{base_url.rstrip('/')}/{filename}"


def grounding_text(deck_label: str | None, lookback_days: int) -> str:
    deck = deck_label or "selected deck"
    return f"Based on {deck}, last {lookback_days} days. Uses review logs and missed-card text only."


def _llm_loading_html(evidence=None, *, grounding: str = "", asset_base_url: str = DEFAULT_ASSET_BASE_URL) -> str:
    magnifier_url = _asset_url(asset_base_url, MAGNIFIER_FILENAME)
    return _panel_html(
        "",
        '<p class="ankilens-loading">'
        "<span>Looking for patterns in the missed cards</span>"
        f'<img class="ankilens-loading-lens" src="{escape(magnifier_url, quote=True)}" alt="" aria-hidden="true">'
        "</p>",
        primary=True,
    )


def _llm_disabled_html(evidence=None, *, grounding: str = "") -> str:
    return _llm_status_html("LLM insights are not enabled for this add-on configuration.", evidence, grounding=grounding)


def _api_key_setup_html(evidence=None, *, grounding: str = "") -> str:
    return _panel_html(
        "",
        f"""
<div class="ankilens-insight-body">
  <p><a href="{ALPHA_FORM_URL}" onclick="event.preventDefault(); pycmd('{JOIN_ALPHA_MESSAGE}')">Join the alpha</a> to get a free OpenRouter API key to get started.</p>
  <p class="ankilens-secondary-text">Already have an OpenRouter key? Open Tools &gt; AnkiLens &gt; Set API key.</p>
</div>
""",
        primary=True,
    )


def _llm_status_html(message: str, evidence=None, *, grounding: str = "") -> str:
    return _panel_html(
        "",
        _paragraph(message),
        primary=True,
    )


def _deck_display_label(deck_name: str) -> str:
    parts = [part.strip() for part in deck_name.split("::") if part.strip()]
    if len(parts) > 3:
        return " / ".join((parts[0], *parts[-2:]))
    if len(parts) > 1:
        return " / ".join(parts)
    return deck_name


def debrief_title() -> str:
    return "AnkiLens"
