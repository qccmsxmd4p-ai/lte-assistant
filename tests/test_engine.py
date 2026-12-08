import pytest

from lte_assistant import LTEAssistant


@pytest.fixture()
def bot():
    return LTEAssistant()


@pytest.mark.parametrize(
    "question, expected",
    [
        ("Qu'est-ce qu'un eNodeB?", "eNodeB (Evolved Node B)"),
        ("Expliquer le rôle du MME", "MME (Mobility Management Entity)"),
        ("Architecture générale LTE", "Architecture du réseau LTE"),
        ("Interface X2", "Interface X2"),
        ("Interface S1", "Interface S1"),
        ("Bande 20", "Bande 20"),
        ("Bandes LTE au Maroc", "Bandes de fréquences LTE principales"),
        ("Différence entre FDD et TDD", "Comparaison entre FDD et TDD"),
        ("OFDMA vs SC-FDMA", "Comparaison entre OFDMA et SC-FDMA"),
        ("Comment fonctionne le MIMO", "MIMO"),
        ("Agrégation de porteuses", "Carrier Aggregation"),
        ("Processus de handover", "Handover"),
        ("QoS en LTE", "QoS"),
        ("Scheduling des ressources", "Scheduling"),
        ("Quel est le débit du LTE ?", "Performances et capacités du LTE"),
    ],
)
def test_topics_return_expected_answer(bot, question, expected):
    assert expected in bot.process_query(question).splitlines()[0]


def test_word_boundary_regression(bot):
    """'comment' contains 'mme' but must not trigger the MME answer."""
    assert "MME" not in bot.process_query("Comment fonctionne le MIMO").splitlines()[0]


def test_performance_answer_does_not_crash(bot):
    assert "Utilisateurs connectés" in bot.process_query("Quelle est la capacité du LTE ?")


def test_greeting_and_history(bot):
    assert bot.process_query("Bonjour").startswith("Bonjour")
    assert len(bot.conversation_history) == 2


def test_save_conversation(bot, tmp_path):
    bot.process_query("Interface X2")
    target = tmp_path / "conv.json"
    bot.save_conversation(str(target))
    assert target.exists() and "X2" in target.read_text(encoding="utf-8")
