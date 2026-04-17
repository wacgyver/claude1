const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");

const VIEW_WIDTH = canvas.width;
const VIEW_HEIGHT = canvas.height;
const WORLD_WIDTH = 3600;

const GRAVITY = 0.7;
const MOVE_SPEED = 4;
const JUMP_SPEED = -14;

const keys = {
  left: false,
  right: false,
  jump: false
};

const player = {
  x: 80,
  y: 420,
  width: 36,
  height: 36,
  vx: 0,
  vy: 0,
  onGround: false
};

const platforms = [
  { x: 0, y: 500, width: 700, height: 40 },
  { x: 760, y: 460, width: 220, height: 25 },
  { x: 1060, y: 420, width: 220, height: 25 },
  { x: 1340, y: 380, width: 220, height: 25 },
  { x: 1630, y: 460, width: 220, height: 25 },
  { x: 1920, y: 430, width: 250, height: 25 },
  { x: 2230, y: 390, width: 220, height: 25 },
  { x: 2510, y: 350, width: 240, height: 25 },
  { x: 2810, y: 420, width: 300, height: 25 },
  { x: 3170, y: 500, width: 430, height: 40 }
];

let cameraX = 0;

window.addEventListener("keydown", (event) => {
  if (event.code === "ArrowLeft" || event.code === "KeyA") {
    keys.left = true;
  }
  if (event.code === "ArrowRight" || event.code === "KeyD") {
    keys.right = true;
  }
  if (event.code === "Space" || event.code === "ArrowUp" || event.code === "KeyW") {
    keys.jump = true;
  }
});

window.addEventListener("keyup", (event) => {
  if (event.code === "ArrowLeft" || event.code === "KeyA") {
    keys.left = false;
  }
  if (event.code === "ArrowRight" || event.code === "KeyD") {
    keys.right = false;
  }
  if (event.code === "Space" || event.code === "ArrowUp" || event.code === "KeyW") {
    keys.jump = false;
  }
});

function updatePlayer() {
  if (keys.left && !keys.right) {
    player.vx = -MOVE_SPEED;
  } else if (keys.right && !keys.left) {
    player.vx = MOVE_SPEED;
  } else {
    player.vx = 0;
  }

  if (keys.jump && player.onGround) {
    player.vy = JUMP_SPEED;
    player.onGround = false;
  }

  player.vy += GRAVITY;

  player.x += player.vx;
  if (player.x < 0) {
    player.x = 0;
  }
  if (player.x + player.width > WORLD_WIDTH) {
    player.x = WORLD_WIDTH - player.width;
  }

  const previousY = player.y;
  player.y += player.vy;
  player.onGround = false;

  for (const platform of platforms) {
    const wasAbove = previousY + player.height <= platform.y;
    const overlapsHorizontally =
      player.x + player.width > platform.x &&
      player.x < platform.x + platform.width;
    const landedOnTop = player.y + player.height >= platform.y;

    if (wasAbove && overlapsHorizontally && landedOnTop && player.vy >= 0) {
      player.y = platform.y - player.height;
      player.vy = 0;
      player.onGround = true;
    }
  }

  if (player.y > VIEW_HEIGHT + 200) {
    player.x = 80;
    player.y = 420;
    player.vx = 0;
    player.vy = 0;
  }
}

function updateCamera() {
  const targetX = player.x - VIEW_WIDTH * 0.35;
  const maxCameraX = WORLD_WIDTH - VIEW_WIDTH;
  cameraX = Math.max(0, Math.min(maxCameraX, targetX));
}

function drawBackground() {
  ctx.fillStyle = "#dbeafe";
  ctx.fillRect(0, 0, VIEW_WIDTH, VIEW_HEIGHT);

  // Decorative horizon stripe to emphasize scrolling.
  ctx.fillStyle = "#bfdbfe";
  ctx.fillRect(0, VIEW_HEIGHT - 170, VIEW_WIDTH, 170);
}

function drawPlatforms() {
  ctx.fillStyle = "#475569";
  for (const platform of platforms) {
    ctx.fillRect(platform.x - cameraX, platform.y, platform.width, platform.height);
  }
}

function drawPlayer() {
  ctx.fillStyle = "#2563eb";
  ctx.fillRect(player.x - cameraX, player.y, player.width, player.height);
}

function drawHud() {
  ctx.fillStyle = "#0f172a";
  ctx.font = "16px Arial";
  ctx.fillText("Move: A/D or Left/Right | Jump: W/Up/Space", 20, 30);
}

function gameLoop() {
  updatePlayer();
  updateCamera();

  drawBackground();
  drawPlatforms();
  drawPlayer();
  drawHud();

  requestAnimationFrame(gameLoop);
}

gameLoop();
