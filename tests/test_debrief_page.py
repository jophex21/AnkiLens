from __future__ import annotations

import unittest

from debrief import Debrief, DebriefEvidence, LlmDebriefSummary, LlmImprovement
from debrief_page import debrief_page_html, llm_summary_html, llm_summary_status_update_js, llm_summary_update_js


def _empty_debrief(*, llm_summary: LlmDebriefSummary | None = None) -> Debrief:
    return Debrief(
        evidence=DebriefEvidence(12, 3, 20, 5),
        llm_summary=llm_summary,
    )


class DebriefPageTest(unittest.TestCase):
    def test_renders_in_window_page_shell(self) -> None:
        html = debrief_page_html(
            _empty_debrief(),
            lookback_days=90,
            deck_options=("Cardiology", "Renal::Tubules", "Zanki::Biochem::Metabolism"),
            selected_deck="Renal::Tubules",
            deck_label="Renal::Tubules",
            asset_base_url="/_addons/anki_lens_test/assets",
        )

        self.assertIn("<main class=\"ankilens-page\">", html)
        self.assertIn("ankilens-brand", html)
        self.assertIn("ankilens-logo", html)
        self.assertIn("/_addons/anki_lens_test/assets/ankilens-dino-logo.png", html)
        self.assertIn("/_addons/anki_lens_test/assets/ankilens-magnifier.png", html)
        self.assertNotIn("/_addons/ankilens/assets/ankilens-dino-logo.png", html)
        self.assertIn("<h1>AnkiLens</h1>", html)
        self.assertIn("ankilens-alpha-badge", html)
        self.assertIn(">Alpha</span>", html)
        self.assertNotIn("Last 90 days", html)
        self.assertNotIn("Renal::Tubules · Last 90 days", html)
        self.assertNotIn("read-only", html)
        self.assertNotIn("scheduling is unchanged", html)
        self.assertNotIn("<select", html)
        self.assertNotIn("</select>", html)
        self.assertIn('class="ankilens-deck-picker"', html)
        self.assertIn('class="ankilens-deck-option selected" aria-current="true"', html)
        self.assertNotIn('id="ankilens-lookback-select"', html)
        self.assertIn("ankilens:deck:", html)
        self.assertIn("ankilens:lookback:", html)
        self.assertNotIn("All decks", html)
        self.assertNotIn('value=""', html)
        self.assertNotIn('title="Renal::Tubules"', html)
        self.assertIn(">Renal / Tubules</button>", html)
        self.assertIn('class="ankilens-menu-picker"', html)
        self.assertIn('class="ankilens-menu-option selected" aria-current="true"', html)
        self.assertIn(">7 days</button>", html)
        self.assertIn(">30 days</button>", html)
        self.assertIn(">90 days</button>", html)
        self.assertIn(">Zanki / Biochem / Metabolism</button>", html)
        self.assertNotIn("Review pattern", html)
        self.assertNotIn("cards with misses", html)
        self.assertNotIn("again rate", html)
        self.assertNotIn("Based on Renal::Tubules, last 90 days.", html)
        self.assertIn("Looking for patterns", html)
        self.assertIn("window.ankilensSetLlmSummary", html)
        self.assertIn("data-ankilens-browse-query", html)
        self.assertIn("ankilens:browse:", html)
        self.assertIn("ankilens:copy:", html)
        self.assertNotIn("Check first", html)
        self.assertNotIn("No action needed yet", html)

    def test_page_shows_llm_disabled_state_without_deterministic_fallback(self) -> None:
        html = debrief_page_html(
            _empty_debrief(),
            lookback_days=30,
            deck_options=("Cardiology",),
            selected_deck="Cardiology",
            llm_enabled=False,
        )

        self.assertIn("LLM insights are not enabled", html)
        self.assertNotIn("Looking for patterns", html)
        self.assertNotIn("Check first", html)

    def test_page_shows_api_key_setup_when_missing_key(self) -> None:
        html = debrief_page_html(
            _empty_debrief(),
            lookback_days=30,
            deck_options=("Cardiology",),
            selected_deck="Cardiology",
            llm_enabled=True,
            api_key_configured=False,
        )

        self.assertIn("Join the alpha", html)
        self.assertIn("free OpenRouter API key", html)
        self.assertIn("https://forms.gle/ZDpPFTfQBCoAShb28", html)
        self.assertIn("ankilens:join-alpha", html)
        self.assertIn("Tools &gt; AnkiLens &gt; Set API key", html)
        self.assertNotIn("openrouter.ai/keys", html)
        self.assertNotIn("llm_api_key", html)
        self.assertNotIn("data-ankilens-api-key-form", html)
        self.assertNotIn("Looking for patterns", html)

    def test_renders_llm_summary_panel(self) -> None:
        summary = LlmDebriefSummary(
            positives=("32 reviewed cards had no misses in this window.",),
            improvements=(
                LlmImprovement(
                    insight="Some valve cards ask for several physiology details at once.",
                    action="Split each valve mechanism into one card.",
                ),
            ),
            study_suggestions=(
                LlmImprovement(
                    insight="Murmur and pressure-volume cards cover similar loading changes.",
                    action="Put murmur changes first, then pressure-volume loop cards.",
                ),
            ),
            action_card_ids=(20, 10, 20),
        )

        html = llm_summary_html(
            summary,
            DebriefEvidence(12, 2, 20, 5),
            grounding="Based on Cardiology, last 30 days. Uses review logs and missed-card text only.",
        )

        self.assertNotIn("Review pattern", html)
        self.assertIn("Based on 20 reviews and 2 missed cards:", html)
        self.assertNotIn("missed cards checked", html)
        self.assertNotIn("patterns to inspect", html)
        self.assertIn("Card improvements", html)
        self.assertIn("Topics to revisit", html)
        self.assertNotIn("What you&#x27;re doing well", html)
        self.assertNotIn("you studied hard, be proud!!", html)
        self.assertNotIn("Areas for improvement", html)
        self.assertIn("ankilens-recommendations", html)
        self.assertNotIn("32 reviewed cards had no misses", html)
        self.assertIn("Some valve cards ask", html)
        self.assertIn("Murmur and pressure-volume", html)
        self.assertIn("Try: Split each valve mechanism", html)
        self.assertIn("ankilens-action", html)
        self.assertNotIn("Cards to inspect", html)
        self.assertIn("Open cards to improve in Browse", html)
        self.assertIn("Copy study steps", html)
        self.assertIn("data-ankilens-browse-query", html)
        self.assertIn("data-ankilens-copy-text", html)
        self.assertIn("cid:20 or cid:10", html)
        self.assertNotIn("25%", html)
        self.assertNotIn("Based on analysis of the last 20 reviews:", html)
        self.assertNotIn("Based on Cardiology, last 30 days.", html)
        self.assertNotIn("Pattern", html)
        self.assertNotIn("Focus", html)
        self.assertNotIn("Why this came up", html)
        self.assertNotIn("Suggested check", html)

    def test_llm_summary_update_js_escapes_html(self) -> None:
        summary = LlmDebriefSummary(
            positives=("<unsafe>",),
            improvements=(LlmImprovement(insight="Check <tags>.", action="Open <unsafe>."),),
        )

        js = llm_summary_update_js(summary)

        self.assertIn("window.ankilensSetLlmSummary", js)
        self.assertIn("&lt;unsafe&gt;", js)
        self.assertNotIn("<unsafe>", js)

    def test_llm_summary_renders_card_quality_placeholder(self) -> None:
        summary = LlmDebriefSummary(
            positives=(),
            improvements=(),
            study_suggestions=(
                LlmImprovement(
                    insight="Smooth ER and rough ER cards are easy to mix up.",
                    action="Put those organelle cards next to each other and compare functions.",
                ),
            ),
        )

        html = llm_summary_html(summary, DebriefEvidence(reviewed_cards=5, missed_cards=1, reviews=6, misses=1))

        self.assertIn("Card improvements", html)
        self.assertIn("The missed cards checked look okay for now.", html)
        self.assertIn("Topics to revisit", html)
        self.assertIn("Smooth ER and rough ER", html)
        self.assertIn("Copy study steps", html)
        self.assertNotIn("Open cards to improve in Browse", html)
        self.assertNotIn("What you&#x27;re doing well", html)
        self.assertNotIn("4 of 5 reviewed cards had no misses", html)

    def test_llm_summary_context_names_top_missed_cards_when_capped(self) -> None:
        summary = LlmDebriefSummary(
            positives=(),
            improvements=(
                LlmImprovement(insight="List cards ask for too many facts.", action="Split each list card into smaller prompts."),
            ),
            action_card_ids=tuple(range(1, 31)),
        )

        html = llm_summary_html(summary, DebriefEvidence(reviewed_cards=500, missed_cards=45, reviews=900, misses=80))

        self.assertIn("Based on 900 reviews and the top 30 missed cards:", html)

    def test_llm_status_update_js_escapes_message(self) -> None:
        js = llm_summary_status_update_js("<missing key>")

        self.assertIn("window.ankilensSetLlmSummary", js)
        self.assertIn("&lt;missing key&gt;", js)
        self.assertNotIn("<missing key>", js)


if __name__ == "__main__":
    unittest.main()
