const WORD_BANKS = {
  "norwegian-english": {
    leftLanguage: "Norwegian",
    words: [
      { left: "katt", english: "cat" },
      { left: "hund", english: "dog" },
      { left: "sol", english: "sun" },
      { left: "måne", english: "moon" },
      { left: "bok", english: "book" },
      { left: "hus", english: "house" },
      { left: "eple", english: "apple" },
      { left: "vann", english: "water" },
      { left: "fugl", english: "bird" },
      { left: "fisk", english: "fish" },
      { left: "sko", english: "shoe" },
      { left: "tre", english: "tree" }
    ]
  },
  "portuguese-english": {
    leftLanguage: "Portuguese",
    words: [
      { left: "gato", english: "cat" },
      { left: "cão", english: "dog" },
      { left: "sol", english: "sun" },
      { left: "lua", english: "moon" },
      { left: "livro", english: "book" },
      { left: "casa", english: "house" },
      { left: "maçã", english: "apple" },
      { left: "água", english: "water" },
      { left: "pássaro", english: "bird" },
      { left: "peixe", english: "fish" },
      { left: "sapato", english: "shoe" },
      { left: "árvore", english: "tree" }
    ]
  }
};

const PAIRS_PER_ROUND = 6;

const leftLanguageColumn = document.getElementById("left-language-column");
const leftLanguageTitle = document.getElementById("left-language-title");
const englishColumn = document.getElementById("english-column");
const languagePairSelect = document.getElementById("language-pair");
const scoreDisplay = document.getElementById("score");
const matchesDisplay = document.getElementById("matches");
const totalPairsDisplay = document.getElementById("total-pairs");
const roundDisplay = document.getElementById("round");
const messageDisplay = document.getElementById("message");
const messagePanel = document.querySelector(".message-panel");
const newRoundButton = document.getElementById("new-round");

const state = {
  score: 0,
  matches: 0,
  round: 1,
  selectedPairKey: "norwegian-english",
  currentPairs: [],
  selectedLeft: null,
  selectedEnglish: null,
  locked: false
};

function shuffle(items) {
  const copy = [...items];

  for (let index = copy.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(Math.random() * (index + 1));
    [copy[index], copy[swapIndex]] = [copy[swapIndex], copy[index]];
  }

  return copy;
}

function updateStatus(message, tone = "") {
  messageDisplay.textContent = message;
  messagePanel.classList.remove("good", "bad");

  if (tone) {
    messagePanel.classList.add(tone);
  }
}

function updateDashboard() {
  scoreDisplay.textContent = String(state.score);
  matchesDisplay.textContent = String(state.matches);
  totalPairsDisplay.textContent = String(state.currentPairs.length);
  roundDisplay.textContent = String(state.round);
}

function clearSelections() {
  state.selectedLeft = null;
  state.selectedEnglish = null;

  document.querySelectorAll(".word-card.selected").forEach((card) => {
    card.classList.remove("selected");
  });
}

function finishRoundIfNeeded() {
  if (state.matches !== state.currentPairs.length) {
    return;
  }

  state.score += 5;
  updateDashboard();
  updateStatus("Amazing! You found every pair. Press New Round to play again.", "good");
}

function markMatch(pairId) {
  document.querySelectorAll(`[data-pair-id="${pairId}"]`).forEach((card) => {
    card.classList.remove("selected");
    card.classList.add("matched");
    card.disabled = true;
  });

  state.matches += 1;
  state.score += 2;
  updateDashboard();
  updateStatus("Great match! Keep going!", "good");
  clearSelections();
  finishRoundIfNeeded();
}

function handleMismatch() {
  state.score = Math.max(0, state.score - 1);
  updateDashboard();
  updateStatus("Not quite. Try another pair.", "bad");

  const firstChoice = state.selectedLeft;
  const secondChoice = state.selectedEnglish;
  state.locked = true;

  window.setTimeout(() => {
    firstChoice?.classList.remove("selected");
    secondChoice?.classList.remove("selected");
    clearSelections();
    state.locked = false;
  }, 700);
}

function checkMatch() {
  if (!state.selectedLeft || !state.selectedEnglish) {
    return;
  }

  const firstPairId = state.selectedLeft.dataset.pairId;
  const secondPairId = state.selectedEnglish.dataset.pairId;

  if (firstPairId === secondPairId) {
    markMatch(firstPairId);
    return;
  }

  handleMismatch();
}

function selectCard(card) {
  if (state.locked || card.classList.contains("matched")) {
    return;
  }

  const isLeftLanguage = card.dataset.language === "left";
  const previousSelection = isLeftLanguage ? state.selectedLeft : state.selectedEnglish;

  if (previousSelection) {
    previousSelection.classList.remove("selected");
  }

  card.classList.add("selected");

  if (isLeftLanguage) {
    state.selectedLeft = card;
  } else {
    state.selectedEnglish = card;
  }

  updateStatus("Now choose the matching word on the other side.");
  checkMatch();
}

function createCard(text, language, pairId) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = text;
  button.className = `word-card ${language}`;
  button.dataset.language = language;
  button.dataset.pairId = pairId;
  button.addEventListener("click", () => selectCard(button));
  return button;
}

function renderBoard() {
  leftLanguageColumn.innerHTML = "";
  englishColumn.innerHTML = "";

  const leftCards = shuffle(state.currentPairs);
  const englishCards = shuffle(state.currentPairs);

  leftCards.forEach((pair) => {
    leftLanguageColumn.appendChild(createCard(pair.left, "left", pair.id));
  });

  englishCards.forEach((pair) => {
    englishColumn.appendChild(createCard(pair.english, "english", pair.id));
  });
}

function startRound(incrementRound = false) {
  if (incrementRound) {
    state.round += 1;
  }

  state.matches = 0;
  state.locked = false;
  clearSelections();

  const bank = WORD_BANKS[state.selectedPairKey];

  state.currentPairs = shuffle(bank.words)
    .slice(0, PAIRS_PER_ROUND)
    .map((pair, index) => ({
      ...pair,
      id: `${state.round}-${index}`
    }));

  renderBoard();
  leftLanguageTitle.textContent = bank.leftLanguage;
  updateDashboard();
  updateStatus(`Choose one ${bank.leftLanguage} word and one English word.`);
}

newRoundButton.addEventListener("click", () => startRound(true));
languagePairSelect.addEventListener("change", () => {
  state.selectedPairKey = languagePairSelect.value;
  state.round = 1;
  state.score = 0;
  startRound(false);
});

startRound();
