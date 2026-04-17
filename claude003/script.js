const WORD_BANKS = {
  "norwegian-english": {
    leftLanguage: "Norwegian",
    rightLanguage: "English",
    words: [
      { left: "katt", right: "cat" },
      { left: "hund", right: "dog" },
      { left: "sol", right: "sun" },
      { left: "måne", right: "moon" },
      { left: "bok", right: "book" },
      { left: "hus", right: "house" },
      { left: "eple", right: "apple" },
      { left: "vann", right: "water" },
      { left: "fugl", right: "bird" },
      { left: "fisk", right: "fish" },
      { left: "sko", right: "shoe" },
      { left: "tre", right: "tree" }
    ],
    sentences: [
      { left: "Jeg liker den røde boka.", right: "I like the red book." },
      { left: "Katten sover på stolen.", right: "The cat is sleeping on the chair." },
      { left: "Vi drikker vann etter skolen.", right: "We drink water after school." },
      { left: "Sola er varm i dag.", right: "The sun is warm today." },
      { left: "Hun har nye sko.", right: "She has new shoes." },
      { left: "Huset vårt er stort.", right: "Our house is big." },
      { left: "Fuglen synger om morgenen.", right: "The bird sings in the morning." },
      { left: "Jeg ser månen i kveld.", right: "I see the moon tonight." }
    ]
  },
  "portuguese-english": {
    leftLanguage: "Portuguese",
    rightLanguage: "English",
    words: [
      { left: "gato", right: "cat" },
      { left: "cão", right: "dog" },
      { left: "sol", right: "sun" },
      { left: "lua", right: "moon" },
      { left: "livro", right: "book" },
      { left: "casa", right: "house" },
      { left: "maçã", right: "apple" },
      { left: "água", right: "water" },
      { left: "pássaro", right: "bird" },
      { left: "peixe", right: "fish" },
      { left: "sapato", right: "shoe" },
      { left: "árvore", right: "tree" }
    ],
    sentences: [
      { left: "Eu gosto do livro azul.", right: "I like the blue book." },
      { left: "O gato está na casa.", right: "The cat is in the house." },
      { left: "Nós bebemos água na escola.", right: "We drink water at school." },
      { left: "A lua está brilhante hoje.", right: "The moon is bright today." },
      { left: "Ela tem um sapato novo.", right: "She has a new shoe." },
      { left: "O pássaro canta cedo.", right: "The bird sings early." },
      { left: "Eu vejo o sol pela manhã.", right: "I see the sun in the morning." },
      { left: "O peixe nada no lago.", right: "The fish swims in the lake." }
    ]
  },
  "german-portuguese": {
    leftLanguage: "German",
    rightLanguage: "Portuguese",
    words: [
      { left: "Katze", right: "gato" },
      { left: "Hund", right: "cão" },
      { left: "Sonne", right: "sol" },
      { left: "Mond", right: "lua" },
      { left: "Buch", right: "livro" },
      { left: "Haus", right: "casa" },
      { left: "Apfel", right: "maçã" },
      { left: "Wasser", right: "água" },
      { left: "Vogel", right: "pássaro" },
      { left: "Fisch", right: "peixe" },
      { left: "Schuh", right: "sapato" },
      { left: "Baum", right: "árvore" }
    ],
    sentences: [
      { left: "Die Katze schläft im Haus.", right: "O gato dorme na casa." },
      { left: "Ich trinke Wasser in der Schule.", right: "Eu bebo água na escola." },
      { left: "Die Sonne ist heute warm.", right: "O sol está quente hoje." },
      { left: "Sie hat ein neues Buch.", right: "Ela tem um livro novo." },
      { left: "Der Vogel singt am Morgen.", right: "O pássaro canta de manhã." },
      { left: "Wir sehen den Mond heute Abend.", right: "Nós vemos a lua esta noite." },
      { left: "Der Fisch schwimmt im Wasser.", right: "O peixe nada na água." },
      { left: "Der Baum ist sehr hoch.", right: "A árvore é muito alta." }
    ]
  }
};

const PAIRS_PER_ROUND = {
  words: 6,
  sentences: 4,
  "build-sentences": 3
};

const leftLanguageColumn = document.getElementById("left-language-column");
const leftLanguageTitle = document.getElementById("left-language-title");
const rightLanguageTitle = document.getElementById("right-language-title");
const rightColumn = document.getElementById("english-column");
const matchingBoard = document.getElementById("matching-board");
const sentenceBuilder = document.getElementById("sentence-builder");
const builderSourceLanguage = document.getElementById("builder-source-language");
const builderSourceText = document.getElementById("builder-source-text");
const builderTargetLanguage = document.getElementById("builder-target-language");
const builderAnswer = document.getElementById("builder-answer");
const builderBank = document.getElementById("builder-bank");
const builderCheckButton = document.getElementById("builder-check");
const builderResetButton = document.getElementById("builder-reset");
const languagePairSelect = document.getElementById("language-pair");
const practiceModeSelect = document.getElementById("practice-mode");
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
  practiceMode: "words",
  currentPairs: [],
  selectedLeft: null,
  selectedRight: null,
  locked: false,
  builder: {
    index: 0,
    selectedTokens: [],
    remainingTokens: []
  }
};

function shuffle(items) {
  const copy = [...items];

  for (let index = copy.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(Math.random() * (index + 1));
    [copy[index], copy[swapIndex]] = [copy[swapIndex], copy[index]];
  }

  return copy;
}

function tokenizeSentence(text) {
  return text.split(" ").filter(Boolean);
}

function normalizeSentence(text) {
  return text.replace(/\s+/g, " ").trim().toLowerCase();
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
  state.selectedRight = null;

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
  updateStatus("Amazing! You finished the round. Press New Round to play again.", "good");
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
  const secondChoice = state.selectedRight;
  state.locked = true;

  window.setTimeout(() => {
    firstChoice?.classList.remove("selected");
    secondChoice?.classList.remove("selected");
    clearSelections();
    state.locked = false;
  }, 700);
}

function checkMatch() {
  if (!state.selectedLeft || !state.selectedRight) {
    return;
  }

  const firstPairId = state.selectedLeft.dataset.pairId;
  const secondPairId = state.selectedRight.dataset.pairId;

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
  const previousSelection = isLeftLanguage ? state.selectedLeft : state.selectedRight;

  if (previousSelection) {
    previousSelection.classList.remove("selected");
  }

  card.classList.add("selected");

  if (isLeftLanguage) {
    state.selectedLeft = card;
  } else {
    state.selectedRight = card;
  }

  const itemType = state.practiceMode === "sentences" ? "sentence" : "word";
  updateStatus(`Now choose the matching ${itemType} on the other side.`);
  checkMatch();
}

function createCard(text, language, pairId) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = text;
  button.className = `word-card ${language}`;
  if (state.practiceMode === "sentences") {
    button.classList.add("sentence-card");
  }
  button.dataset.language = language;
  button.dataset.pairId = pairId;
  button.addEventListener("click", () => selectCard(button));
  return button;
}

function renderMatchingBoard() {
  leftLanguageColumn.innerHTML = "";
  rightColumn.innerHTML = "";

  const leftCards = shuffle(state.currentPairs);
  const rightCards = shuffle(state.currentPairs);

  leftCards.forEach((pair) => {
    leftLanguageColumn.appendChild(createCard(pair.left, "left", pair.id));
  });

  rightCards.forEach((pair) => {
    rightColumn.appendChild(createCard(pair.right, "right", pair.id));
  });
}

function renderBuilder() {
  const pair = state.currentPairs[state.builder.index];
  const bank = WORD_BANKS[state.selectedPairKey];

  builderSourceLanguage.textContent = bank.leftLanguage;
  builderSourceText.textContent = pair.left;
  builderTargetLanguage.textContent = `${bank.rightLanguage}: Tap words in the right order.`;

  builderAnswer.innerHTML = "";
  builderBank.innerHTML = "";

  if (state.builder.selectedTokens.length === 0) {
    const placeholder = document.createElement("span");
    placeholder.textContent = "Tap words below to build the sentence.";
    placeholder.className = "token placeholder";
    builderAnswer.appendChild(placeholder);
  } else {
    state.builder.selectedTokens.forEach((token, index) => {
      const tokenButton = document.createElement("button");
      tokenButton.type = "button";
      tokenButton.className = "token";
      tokenButton.textContent = token;
      tokenButton.addEventListener("click", () => {
        state.builder.selectedTokens.splice(index, 1);
        state.builder.remainingTokens.push(token);
        renderBuilder();
      });
      builderAnswer.appendChild(tokenButton);
    });
  }

  state.builder.remainingTokens.forEach((token, index) => {
    const tokenButton = document.createElement("button");
    tokenButton.type = "button";
    tokenButton.className = "token";
    tokenButton.textContent = token;
    tokenButton.addEventListener("click", () => {
      const selected = state.builder.remainingTokens.splice(index, 1)[0];
      state.builder.selectedTokens.push(selected);
      renderBuilder();
    });
    builderBank.appendChild(tokenButton);
  });
}

function resetBuilderForCurrentSentence() {
  const pair = state.currentPairs[state.builder.index];
  state.builder.selectedTokens = [];
  state.builder.remainingTokens = shuffle(tokenizeSentence(pair.right));
  renderBuilder();
}

function completeBuilderSentence() {
  state.matches += 1;
  state.score += 3;
  updateDashboard();

  if (state.matches >= state.currentPairs.length) {
    finishRoundIfNeeded();
    return;
  }

  state.builder.index += 1;
  updateStatus("Nice! Build the next sentence.", "good");
  resetBuilderForCurrentSentence();
}

function checkBuilderSentence() {
  const pair = state.currentPairs[state.builder.index];
  const attempted = state.builder.selectedTokens.join(" ");

  if (normalizeSentence(attempted) === normalizeSentence(pair.right)) {
    updateStatus("Excellent sentence! Keep going!", "good");
    completeBuilderSentence();
    return;
  }

  state.score = Math.max(0, state.score - 1);
  updateDashboard();
  updateStatus("Almost! Try adjusting the word order.", "bad");
}

function toggleModeLayouts() {
  const isBuilderMode = state.practiceMode === "build-sentences";
  matchingBoard.hidden = isBuilderMode;
  sentenceBuilder.hidden = !isBuilderMode;
}

function startRound(incrementRound = false) {
  if (incrementRound) {
    state.round += 1;
  }

  state.matches = 0;
  state.locked = false;
  clearSelections();

  const bank = WORD_BANKS[state.selectedPairKey];
  const setKey = state.practiceMode === "build-sentences" ? "sentences" : state.practiceMode;
  const activeSet = bank[setKey];
  const pairsThisRound = PAIRS_PER_ROUND[state.practiceMode];

  state.currentPairs = shuffle(activeSet)
    .slice(0, pairsThisRound)
    .map((pair, index) => ({
      ...pair,
      id: `${state.round}-${index}`
    }));

  leftLanguageTitle.textContent = bank.leftLanguage;
  rightLanguageTitle.textContent = bank.rightLanguage;
  toggleModeLayouts();
  updateDashboard();

  if (state.practiceMode === "build-sentences") {
    state.builder.index = 0;
    updateStatus(`Read the ${bank.leftLanguage} sentence and build it in ${bank.rightLanguage}.`);
    resetBuilderForCurrentSentence();
    return;
  }

  renderMatchingBoard();
  const itemType = state.practiceMode === "sentences" ? "sentence" : "word";
  updateStatus(`Choose one ${bank.leftLanguage} ${itemType} and one ${bank.rightLanguage} ${itemType}.`);
}

newRoundButton.addEventListener("click", () => startRound(true));
builderCheckButton.addEventListener("click", checkBuilderSentence);
builderResetButton.addEventListener("click", resetBuilderForCurrentSentence);

languagePairSelect.addEventListener("change", () => {
  state.selectedPairKey = languagePairSelect.value;
  state.round = 1;
  state.score = 0;
  startRound(false);
});

practiceModeSelect.addEventListener("change", () => {
  state.practiceMode = practiceModeSelect.value;
  state.round = 1;
  state.score = 0;
  startRound(false);
});

startRound();
