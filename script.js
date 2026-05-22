const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const hud = document.getElementById("hud");
const status = document.getElementById("status");
const menu = document.getElementById("menu");

const WIDTH = canvas.width;
const HEIGHT = canvas.height;

const CHARACTERS = [
  {
    id: "LUCY",
    name: "Lucy",
    title: "Assault Style",
    speed: 4.8,
    damageMultiplier: 1.05,
    healthDrain: 0,
    color: "#5c69ff",
    accent: "#87a3ff",
    health: 132,
    radius: 30,
    description: "Full-form Lucy with precise vectors and lethal arm blades.",
    traits: ["Arm blade vectors", "Mid-range control", "Dismember strikes"],
    abilities: ["Vector Dismember", "Snatch Strike", "Phasing Assault"],
  },
  {
    id: "NYU",
    name: "Nyu",
    title: "Trickster",
    speed: 6.6,
    damageMultiplier: 0.82,
    healthDrain: 0,
    color: "#ff6bc0",
    accent: "#ff9ce1",
    health: 112,
    radius: 26,
    description: "Nyu's evasive form, using speed and confusion to outmaneuver foes.",
    traits: ["High mobility", "Rapid dash", "Slip and strike"],
    abilities: ["Slip Dash", "Confusion Grab", "Fast Recovery"],
  },
  {
    id: "DNA",
    name: "DNA Voice",
    title: "Power Style",
    speed: 3.8,
    damageMultiplier: 1.6,
    healthDrain: 2.8,
    color: "#ff5476",
    accent: "#ff8b9a",
    health: 98,
    radius: 32,
    description: "Sin Devil Trigger-inspired DNA Voice with overwhelming destructive power.",
    traits: ["Explosive damage", "Vibration aura", "Health tradeoff"],
    abilities: ["Entropy Burst", "Vibration Field", "Nuclear Fusion"],
  },
];

const FORMS = CHARACTERS.reduce((acc, character) => {
  acc[character.id] = character;
  return acc;
}, {});

const LOCATIONS = [
  {
    id: "DRI",
    name: "Research Institute",
    description: "Haunted labs, concrete corridors, and experimental cages.",
    theme: "#4b6b8a",
    mapX: 14,
    mapY: 18,
    connections: ["KAMAKURA"],
    mission: {
      label: "Containment Breach",
      objective: "Secure the lab, rescue captured subjects, and purge the mutated vectors.",
      targetWaves: 4,
      enemyOrder: ["SAT", "SAT", "NANA", "MARIKO"],
      waveBonus: 0,
    },
    objects: [
      { x: 220, y: 260, width: 120, height: 50, type: "crate" },
      { x: 780, y: 180, width: 90, height: 90, type: "rock" },
      { x: 520, y: 420, width: 140, height: 40, type: "debris" },
    ],
  },
  {
    id: "KAMAKURA",
    name: "Kamakura Beach",
    description: "Open sand, sea wind and vector-slammed boulders.",
    theme: "#6a9dbb",
    mapX: 64,
    mapY: 22,
    connections: ["DRI", "CITY"],
    mission: {
      label: "Beach Assault",
      objective: "Hunt the coastal patrols quickly before reinforcements regroup.",
      targetWaves: 5,
      enemyOrder: ["NANA", "SAT", "NANA", "MARIKO", "SAT"],
      waveBonus: 1,
    },
    objects: [
      { x: 180, y: 320, width: 100, height: 40, type: "rock" },
      { x: 700, y: 250, width: 80, height: 80, type: "rock" },
      { x: 520, y: 150, width: 120, height: 50, type: "debris" },
    ],
  },
  {
    id: "CITY",
    name: "City Streets",
    description: "Tight alleys, rubble, and towering vehicular hazards.",
    theme: "#4d5568",
    mapX: 42,
    mapY: 70,
    connections: ["KAMAKURA"],
    mission: {
      label: "Urban Strike",
      objective: "Break the blockade, clear the streets, and outlast the toughest guardians.",
      targetWaves: 6,
      enemyOrder: ["SAT", "NANA", "SAT", "MARIKO", "MARIKO"],
      waveBonus: 2,
    },
    objects: [
      { x: 150, y: 320, width: 60, height: 150, type: "crate" },
      { x: 800, y: 250, width: 100, height: 100, type: "crate" },
      { x: 500, y: 520, width: 200, height: 50, type: "debris" },
    ],
  },
];

const STATE = {
  MENU: "MENU",
  PLAYING: "PLAYING",
  PAUSED: "PAUSED",
  GAME_OVER: "GAME_OVER",
  VICTORY: "VICTORY",
};

const input = {
  up: false,
  down: false,
  left: false,
  right: false,
  attack: false,
  snatch: false,
};

let gameState = STATE.MENU;
let currentForm = FORMS.LUCY;
let selectedCharacter = FORMS.LUCY;
let selectedLocation = null;
let lastMousePos = { x: WIDTH / 2, y: HEIGHT / 2 };
const mapCanvas = document.getElementById("mapCanvas");
const mapCtx = mapCanvas.getContext("2d");
let score = 0;
let wave = 0;
let styleMeter = 0;
let combo = 0;
let lastHitTime = 0;
let enemies = [];
let objects = [];
let vibrationActive = false;
let vibrationTimer = 0;
let player = null;
let lastFrameTime = performance.now();
const characterGrid = document.getElementById("characterGrid");
const mapGrid = document.getElementById("mapGrid");
const selectionSummary = document.getElementById("selectionSummary");
const startButton = document.getElementById("startButton");

class Player {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.radius = 28;
    this.health = 120;
    this.maxHealth = 120;
    this.speed = currentForm.speed;
    this.direction = 0;
    this.attackCooldown = 0;
    this.snatchCooldown = 0;
  }

  update(dt) {
    let dx = 0;
    let dy = 0;
    if (input.up) dy -= 1;
    if (input.down) dy += 1;
    if (input.left) dx -= 1;
    if (input.right) dx += 1;

    if (dx !== 0 || dy !== 0) {
      const mag = Math.sqrt(dx * dx + dy * dy);
      dx /= mag;
      dy /= mag;
      this.x += dx * this.speed;
      this.y += dy * this.speed;
      this.direction = Math.atan2(dy, dx);
      if (vibrationActive && currentForm === FORMS.DNA) {
        this.health = Math.max(0, this.health - currentForm.healthDrain * dt);
      }
    }

    this.x = clamp(this.x, this.radius + 20, WIDTH - this.radius - 20);
    this.y = clamp(this.y, this.radius + 60, HEIGHT - this.radius - 20);

    if (this.attackCooldown > 0) this.attackCooldown -= dt;
    if (this.snatchCooldown > 0) this.snatchCooldown -= dt;
  }

  draw() {
    ctx.save();
    ctx.translate(this.x, this.y);

    const bodyColor = vibrationActive ? "rgba(255, 84, 118, 0.95)" : currentForm.color;
    const outline = "rgba(255,255,255,0.22)";

    const gradient = ctx.createRadialGradient(-this.radius * 0.18, -this.radius * 0.35, 2, 0, 0, this.radius * 1.04);
    gradient.addColorStop(0, "rgba(255,255,255,0.8)");
    gradient.addColorStop(0.2, bodyColor);
    gradient.addColorStop(1, "rgba(10, 10, 30, 0.95)");

    ctx.fillStyle = gradient;
    ctx.beginPath();
    ctx.ellipse(0, 0, this.radius * 1.05, this.radius * 1.2, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "rgba(0,0,0,0.18)";
    ctx.beginPath();
    ctx.ellipse(0, this.radius * 0.35, this.radius * 0.88, this.radius * 0.26, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = outline;
    ctx.lineWidth = 3;
    ctx.stroke();

    ctx.fillStyle = "rgba(255,255,255,0.25)";
    ctx.beginPath();
    ctx.ellipse(-this.radius * 0.16, -this.radius * 0.24, this.radius * 0.74, this.radius * 0.4, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = bodyColor;
    ctx.beginPath();
    ctx.ellipse(0, -this.radius * 0.48, this.radius * 0.5, this.radius * 0.3, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "rgba(255,255,255,0.24)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(0, -this.radius * 0.48, this.radius * 0.5, this.radius * 0.3, 0, 0, Math.PI * 2);
    ctx.stroke();

    ctx.fillStyle = "rgba(255,255,255,0.12)";
    ctx.fillRect(-this.radius * 0.36, -this.radius * 0.35, this.radius * 0.72, this.radius * 0.22);

    if (currentForm.id === "LUCY") {
      const hairGradient = ctx.createRadialGradient(-this.radius * 0.15, -this.radius * 0.7, 2, 0, -this.radius * 0.2, this.radius * 1.1);
      hairGradient.addColorStop(0, "rgba(255, 131, 176, 0.98)");
      hairGradient.addColorStop(1, "rgba(198, 86, 162, 0.9)");
      ctx.fillStyle = hairGradient;
      ctx.beginPath();
      ctx.ellipse(0, -this.radius * 1.05, this.radius * 0.98, this.radius * 0.8, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "rgba(255,255,255,0.25)";
      ctx.beginPath();
      ctx.ellipse(0, -this.radius * 0.7, this.radius * 0.4, this.radius * 0.2, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "rgba(255,255,255,0.06)";
      ctx.beginPath();
      ctx.ellipse(-this.radius * 0.22, -this.radius * 0.95, this.radius * 0.14, this.radius * 0.12, -0.24, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(this.radius * 0.22, -this.radius * 0.95, this.radius * 0.14, this.radius * 0.12, 0.24, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "rgba(40, 20, 25, 0.94)";
      ctx.beginPath();
      ctx.ellipse(0, -this.radius * 0.05, this.radius * 0.52, this.radius * 0.92, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = "rgba(255,255,255,0.12)";
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.ellipse(0, -this.radius * 0.1, this.radius * 0.38, this.radius * 0.76, 0, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 238, 242, 0.98)";
      ctx.beginPath();
      ctx.ellipse(0, -this.radius * 0.75, this.radius * 0.26, this.radius * 0.16, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "rgba(0,0,0,0.2)";
      ctx.beginPath();
      ctx.ellipse(-this.radius * 0.1, -this.radius * 0.8, 5, 7, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(this.radius * 0.1, -this.radius * 0.8, 5, 7, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "rgba(255,255,255,0.1)";
      ctx.beginPath();
      ctx.moveTo(-this.radius * 0.35, -this.radius * 0.45);
      ctx.lineTo(this.radius * 0.35, -this.radius * 0.45);
      ctx.lineTo(this.radius * 0.1, -this.radius * 0.2);
      ctx.lineTo(-this.radius * 0.1, -this.radius * 0.2);
      ctx.closePath();
      ctx.fill();

      ctx.fillStyle = "rgba(16,8,22,0.96)";
      ctx.beginPath();
      ctx.moveTo(-this.radius * 0.45, -this.radius * 0.32);
      ctx.lineTo(this.radius * 0.45, -this.radius * 0.32);
      ctx.lineTo(this.radius * 0.24, -this.radius * 0.05);
      ctx.lineTo(-this.radius * 0.24, -this.radius * 0.05);
      ctx.closePath();
      ctx.fill();

      ctx.strokeStyle = "rgba(255,255,255,0.14)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-this.radius * 0.45, -this.radius * 0.32);
      ctx.lineTo(this.radius * 0.45, -this.radius * 0.32);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(-this.radius * 0.25, -this.radius * 0.22);
      ctx.lineTo(this.radius * 0.25, -this.radius * 0.22);
      ctx.stroke();
    }

    if (currentForm.id === "NYU") {
      ctx.fillStyle = "rgba(255,255,255,0.24)";
      ctx.beginPath();
      ctx.ellipse(-this.radius * 0.78, -12, 10, 18, -0.6, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(this.radius * 0.78, -12, 10, 18, 0.6, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = "rgba(255,255,255,0.5)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(-this.radius * 0.3, -this.radius * 0.1);
      ctx.lineTo(-this.radius * 1.1, -22);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(this.radius * 0.3, -this.radius * 0.1);
      ctx.lineTo(this.radius * 1.1, -22);
      ctx.stroke();
    }

    if (currentForm.id === "DNA") {
      ctx.strokeStyle = "rgba(255, 84, 118, 0.42)";
      ctx.lineWidth = 8;
      ctx.beginPath();
      ctx.arc(0, 0, this.radius + 14, 0, Math.PI * 2);
      ctx.stroke();
      ctx.strokeStyle = "rgba(255, 255, 255, 0.16)";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(0, 0, this.radius + 26, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 215, 220, 0.5)";
      ctx.beginPath();
      ctx.ellipse(0, -this.radius * 0.55, this.radius * 0.8, 14, 0, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.restore();

    for (let i = 0; i < 8; i += 1) {
      const angle = (i / 8) * Math.PI * 2 + (vibrationActive ? performance.now() / 220 : 0);
      const length = 90 + (vibrationActive ? 22 : 0);
      const tx = this.x + Math.cos(angle) * length;
      const ty = this.y + Math.sin(angle) * length;
      ctx.strokeStyle = vibrationActive ? "rgba(255, 96, 180, 0.9)" : "rgba(160, 190, 255, 0.35)";
      ctx.lineWidth = vibrationActive ? 5 : 2;
      ctx.beginPath();
      ctx.moveTo(this.x, this.y);
      ctx.lineTo(tx, ty);
      ctx.stroke();
    }
  }
}

class Enemy {
  constructor(x, y, type) {
    this.x = x;
    this.y = y;
    this.radius = type === "MARIKO" ? 30 : type === "NANA" ? 24 : 20;
    this.health = type === "MARIKO" ? 100 : type === "NANA" ? 52 : 28;
    this.maxHealth = this.health;
    this.speed = type === "MARIKO" ? 2.6 : type === "NANA" ? 3.4 : 2.2;
    this.type = type;
    this.attackTimer = 0;
    this.damage = type === "MARIKO" ? 14 : type === "NANA" ? 9 : 6;
    this.defense = type === "MARIKO" ? 0.65 : type === "NANA" ? 0.45 : 0.2;
  }

  update(dt) {
    const dx = player.x - this.x;
    const dy = player.y - this.y;
    const dist = Math.hypot(dx, dy);
    if (dist > 90) {
      const nx = dx / dist;
      const ny = dy / dist;
      this.x += nx * this.speed;
      this.y += ny * this.speed;
    } else {
      this.attackTimer -= dt;
      if (this.attackTimer <= 0) {
        player.health = Math.max(0, player.health - this.damage);
        this.attackTimer = 1.2;
      }
    }
  }

  draw() {
    const theme = this.type === "MARIKO" ? "#d14c4c" : this.type === "NANA" ? "#ee9a9a" : "#999aa7";
    ctx.fillStyle = theme;
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,0.2)";
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.fillStyle = "rgba(255,255,255,0.95)";
    ctx.fillRect(this.x - this.radius, this.y - this.radius - 12, (this.health / this.maxHealth) * this.radius * 2, 6);
  }
}

class EnvObject {
  constructor(x, y, width, height, type) {
    this.x = x;
    this.y = y;
    this.width = width;
    this.height = height;
    this.type = type;
    this.vx = 0;
    this.vy = 0;
    this.isMoving = false;
  }

  update(dt) {
    if (this.isMoving) {
      this.x += this.vx;
      this.y += this.vy;
      this.vx *= 0.95;
      this.vy *= 0.95;
      if (Math.abs(this.vx) < 0.1 && Math.abs(this.vy) < 0.1) {
        this.vx = 0;
        this.vy = 0;
        this.isMoving = false;
      }
    }
  }

  draw() {
    const colors = {
      rock: "#7b7b8a",
      crate: "#4e3a20",
      debris: "#805d3c",
      weapon: "#ff7f73",
    };
    ctx.fillStyle = colors[this.type] || "#999";
    ctx.fillRect(this.x, this.y, this.width, this.height);
  }
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function startGame(form, location) {
  currentForm = form;
  selectedLocation = location || selectedLocation || LOCATIONS[0];
  player = new Player(WIDTH / 2, HEIGHT / 2);
  player.maxHealth = currentForm.health;
  player.health = currentForm.health;
  player.radius = currentForm.radius;
  player.speed = currentForm.speed;
  wave = 0;
  score = 0;
  styleMeter = 0;
  combo = 0;
  vibrationActive = false;
  vibrationTimer = 0;
  enemies = [];
  objects = [];
  setupObjects();
  nextWave();
  gameState = STATE.PLAYING;
  menu.style.display = "none";
}

function setupObjects() {
  const location = selectedLocation || LOCATIONS[0];
  objects = location.objects.map((obj) => new EnvObject(obj.x, obj.y, obj.width, obj.height, obj.type));
}

function nextWave() {
  wave += 1;
  const mission = selectedLocation.mission || {};
  const count = 3 + wave + (mission.waveBonus || 0);
  const order = mission.enemyOrder || ["SAT", "NANA", "MARIKO"];

  for (let i = 0; i < count; i += 1) {
    const type = order[(wave + i) % order.length];
    const x = i % 2 === 0 ? randomInt(80, 220) : randomInt(WIDTH - 220, WIDTH - 80);
    const y = randomInt(100, HEIGHT - 120);
    enemies.push(new Enemy(x, y, type));
  }
}

function update(dt) {
  if (gameState !== STATE.PLAYING) return;

  player.speed = currentForm.speed;
  player.update(dt);
  if (player.health <= 0) {
    gameState = STATE.GAME_OVER;
    return;
  }

  enemies.forEach((enemy) => enemy.update(dt));
  objects.forEach((obj) => obj.update(dt));

  if (enemies.length === 0) {
    if (wave >= 4) {
      gameState = STATE.VICTORY;
    } else {
      nextWave();
    }
  }

  if (input.attack && player.attackCooldown <= 0) {
    player.attackCooldown = 0.35;
    performAttack();
  }

  if (input.snatch && player.snatchCooldown <= 0) {
    player.snatchCooldown = 0.55;
    performSnatch();
  }

  if (vibrationActive && player.health <= 6) {
    vibrationActive = false;
  }

  if (vibrationActive) {
    vibrationTimer = Math.max(0, vibrationTimer - dt);
    if (vibrationTimer <= 0) {
      vibrationActive = false;
    }
  }

  if (performance.now() - lastHitTime > 2500) {
    combo = 0;
  }

  const maxMeter = 120;
  styleMeter = clamp(styleMeter, 0, maxMeter);
}

function performAttack() {
  const attackRange = 120;
  let hit = false;
  enemies.forEach((enemy) => {
    const dist = Math.hypot(enemy.x - player.x, enemy.y - player.y);
    if (dist <= attackRange) {
      hit = true;
      const baseDamage = 12 * currentForm.damageMultiplier * (vibrationActive ? 1.8 : 1);
      const damage = baseDamage * (1 - enemy.defense * (vibrationActive ? 0.6 : 1));
      enemy.health -= damage;
      if (enemy.health <= 0) {
        enemy.health = 0;
      }
      styleMeter += 12;
      lastHitTime = performance.now();
      combo += 1;
      score += Math.floor(damage * 2 + combo * 2);
      if (combo > 1) styleMeter += 5;
      if (vibrationActive) styleMeter += 8;
    }
  });

  enemies = enemies.filter((enemy) => enemy.health > 0);
  if (!hit) {
    combo = 0;
  }
}

function performSnatch() {
  const target = enemies.reduce((closest, enemy) => {
    const dist = Math.hypot(enemy.x - lastMousePos.x, enemy.y - lastMousePos.y);
    if (!closest || dist < closest.dist) {
      return { enemy, dist };
    }
    return closest;
  }, null);

  if (target && target.dist < 260) {
    const enemy = target.enemy;
    const dx = player.x - enemy.x;
    const dy = player.y - enemy.y;
    const dist = Math.hypot(dx, dy);
    const strength = 10;
    enemy.x += (dx / dist) * strength;
    enemy.y += (dy / dist) * strength;
    styleMeter += 10;
    combo += 1;
    score += 20;
    lastHitTime = performance.now();
  }
}

function draw() {
  ctx.clearRect(0, 0, WIDTH, HEIGHT);

  const theme = selectedLocation ? selectedLocation.theme : "#11111d";
  ctx.fillStyle = theme;
  ctx.fillRect(0, 0, WIDTH, HEIGHT);

  ctx.save();
  for (let x = 0; x <= WIDTH; x += 80) {
    ctx.strokeStyle = "rgba(255,255,255,0.03)";
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, HEIGHT);
    ctx.stroke();
  }
  for (let y = 0; y <= HEIGHT; y += 80) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(WIDTH, y);
    ctx.stroke();
  }
  ctx.restore();

  objects.forEach((obj) => obj.draw());
  enemies.forEach((enemy) => enemy.draw());
  player.draw();
  drawHUD();

  if (gameState === STATE.MENU) {
    drawOverlay("Select a form to begin your assault.");
  } else if (gameState === STATE.PAUSED) {
    drawOverlay("Paused. Press Esc to resume.");
  } else if (gameState === STATE.GAME_OVER) {
    drawOverlay("Game Over. Press any form button to restart.");
  } else if (gameState === STATE.VICTORY) {
    drawOverlay("Victory! The waves are cleared.");
  }
}

function drawHUD() {
  const barX = 24;
  const barY = 24;
  const barWidth = 380;
  const barHeight = 18;

  ctx.fillStyle = "rgba(255,255,255,0.08)";
  ctx.fillRect(barX - 4, barY - 4, barWidth + 8, barHeight + 8);
  ctx.fillStyle = "#090a0f";
  ctx.fillRect(barX, barY, barWidth, barHeight);
  ctx.fillStyle = "#fa4c75";
  ctx.fillRect(barX, barY, (player.health / player.maxHealth) * barWidth, barHeight);
  ctx.strokeStyle = "#ffffff";
  ctx.strokeRect(barX, barY, barWidth, barHeight);
  ctx.fillStyle = "#ddd";
  ctx.font = "14px Arial";
  ctx.fillText(`HP ${Math.floor(player.health)} / ${player.maxHealth}`, barX + 8, barY + 14);

  const meterX = WIDTH - barWidth - 24;
  ctx.fillStyle = "rgba(255,255,255,0.08)";
  ctx.fillRect(meterX - 4, barY - 4, barWidth + 8, barHeight + 8);
  ctx.fillStyle = "#090a0f";
  ctx.fillRect(meterX, barY, barWidth, barHeight);
  ctx.fillStyle = "#7a4ef8";
  ctx.fillRect(meterX, barY, (styleMeter / 120) * barWidth, barHeight);
  ctx.strokeStyle = "#ffffff";
  ctx.strokeRect(meterX, barY, barWidth, barHeight);
  ctx.fillStyle = "#ddd";
  ctx.fillText(`STYLE ${Math.floor(styleMeter)} (${getStyleRank()})`, meterX + 8, barY + 14);

  ctx.fillStyle = "#fff";
  ctx.font = "18px Arial";
  ctx.fillText(`Wave: ${wave}/${selectedLocation?.mission?.targetWaves || 4}`, 24, HEIGHT - 104);
  ctx.fillText(`Score: ${score}`, 24, HEIGHT - 80);
  ctx.fillText(`Combo: x${combo}`, 24, HEIGHT - 56);
  ctx.fillText(`Mission: ${selectedLocation?.mission?.label || "Unknown"}`, 24, HEIGHT - 32);
  ctx.fillText(`Form: ${currentForm.name}`, WIDTH - 220, HEIGHT - 30);
  if (vibrationActive) {
    ctx.fillStyle = "#ff8c9f";
    ctx.fillText(`Vibration: ${Math.ceil(vibrationTimer)}s`, WIDTH - 260, HEIGHT - 54);
  }

  drawMiniMap();
}

function drawMiniMap() {
  const mapX = WIDTH - 250;
  const mapY = 90;
  const mapW = 220;
  const mapH = 130;
  const scaleX = mapW / WIDTH;
  const scaleY = mapH / HEIGHT;

  ctx.save();
  ctx.globalAlpha = 0.9;
  ctx.fillStyle = "#090a0f";
  ctx.fillRect(mapX, mapY, mapW, mapH);
  ctx.strokeStyle = "rgba(255, 255, 255, 0.4)";
  ctx.lineWidth = 2;
  ctx.strokeRect(mapX, mapY, mapW, mapH);
  ctx.fillStyle = "#fff";
  ctx.font = "12px Arial";
  ctx.fillText("Mini Map", mapX + 10, mapY + 18);

  objects.forEach((obj) => {
    const ox = mapX + obj.x * scaleX;
    const oy = mapY + obj.y * scaleY;
    const ow = Math.max(5, obj.width * scaleX);
    const oh = Math.max(4, obj.height * scaleY);
    ctx.fillStyle = "rgba(255, 220, 120, 0.75)";
    ctx.fillRect(ox, oy, ow, oh);
  });

  enemies.forEach((enemy) => {
    const ex = mapX + enemy.x * scaleX;
    const ey = mapY + enemy.y * scaleY;
    ctx.fillStyle = enemy.type === "MARIKO" ? "#ff9f72" : enemy.type === "NANA" ? "#ffb3c2" : "#8fc9ff";
    ctx.beginPath();
    ctx.arc(ex, ey, 4, 0, Math.PI * 2);
    ctx.fill();
  });

  if (player) {
    const px = mapX + player.x * scaleX;
    const py = mapY + player.y * scaleY;
    ctx.fillStyle = "#7cff5a";
    ctx.beginPath();
    ctx.arc(px, py, 5, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,0.8)";
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }

  ctx.restore();
}

function drawOverlay(text) {
  ctx.save();
  ctx.fillStyle = "rgba(0, 0, 0, 0.72)";
  ctx.fillRect(0, 0, WIDTH, HEIGHT);
  ctx.fillStyle = "#fff";
  ctx.font = "42px Arial";
  ctx.textAlign = "center";
  ctx.fillText(text, WIDTH / 2, HEIGHT / 2 - 20);
  ctx.font = "20px Arial";
  ctx.fillText("Use menu buttons to restart or continue.", WIDTH / 2, HEIGHT / 2 + 30);
  ctx.restore();
}

function updateStatus() {
  const missionLabel = selectedLocation?.mission?.label || "Mission";
  const missionObjective = selectedLocation?.mission?.objective || "Defeat the enemy waves.";
  const missionTarget = selectedLocation?.mission?.targetWaves || 4;

  status.innerHTML = `
    <h3>${currentForm.name} - ${currentForm.title}</h3>
    <p>${currentForm.description}</p>
    <div class="location-objective">
      <strong>${missionLabel}</strong>
      <p>${missionObjective}</p>
    </div>
    <ul>
      <li>Base speed: ${currentForm.speed}</li>
      <li>Damage multiplier: ${currentForm.damageMultiplier}</li>
      <li>Health drain while Vibration: ${currentForm.healthDrain.toFixed(1)} HP/s</li>
      <li>Form health: ${currentForm.health}</li>
      <li>Current stage: ${selectedLocation ? selectedLocation.name : "Unknown"}</li>
      <li>Wave ${wave} of ${missionTarget}</li>
    </ul>
  `;
}

function gameLoop(timestamp) {
  const dt = Math.min((timestamp - lastFrameTime) / 1000, 0.04);
  lastFrameTime = timestamp;
  update(dt);
  draw();
  updateStatus();
  requestAnimationFrame(gameLoop);
}

function toggleVibration() {
  if (gameState !== STATE.PLAYING) return;
  if (!vibrationActive) {
    vibrationActive = true;
    vibrationTimer = 8;
    styleMeter += 20;
  } else {
    vibrationActive = false;
  }
}

function changeForm() {
  const forms = [FORMS.LUCY, FORMS.NYU, FORMS.DNA];
  const idx = forms.indexOf(currentForm);
  currentForm = forms[(idx + 1) % forms.length];
  player.speed = currentForm.speed;
}

window.addEventListener("keydown", (event) => {
  if (event.key === "w" || event.key === "ArrowUp") input.up = true;
  if (event.key === "s" || event.key === "ArrowDown") input.down = true;
  if (event.key === "a" || event.key === "ArrowLeft") input.left = true;
  if (event.key === "d" || event.key === "ArrowRight") input.right = true;
  if (event.key === "e") toggleVibration();
  if (event.key === "q") changeForm();
  if (event.key === "Escape") {
    if (gameState === STATE.PLAYING) {
      gameState = STATE.PAUSED;
    } else if (gameState === STATE.PAUSED) {
      gameState = STATE.PLAYING;
    }
  }
});

window.addEventListener("keyup", (event) => {
  if (event.key === "w" || event.key === "ArrowUp") input.up = false;
  if (event.key === "s" || event.key === "ArrowDown") input.down = false;
  if (event.key === "a" || event.key === "ArrowLeft") input.left = false;
  if (event.key === "d" || event.key === "ArrowRight") input.right = false;
});

canvas.addEventListener("mousemove", (event) => {
  const rect = canvas.getBoundingClientRect();
  lastMousePos.x = event.clientX - rect.left;
  lastMousePos.y = event.clientY - rect.top;
});

canvas.addEventListener("mousedown", (event) => {
  if (gameState !== STATE.PLAYING) return;
  if (event.button === 0) input.attack = true;
  if (event.button === 2) input.snatch = true;
});

canvas.addEventListener("mouseup", (event) => {
  if (event.button === 0) input.attack = false;
  if (event.button === 2) input.snatch = false;
});

canvas.addEventListener("contextmenu", (event) => event.preventDefault());

window.addEventListener("blur", () => {
  input.up = input.down = input.left = input.right = false;
  input.attack = input.snatch = false;
});

function selectCharacter(character) {
  selectedCharacter = character;
  renderCharacterCards();
  updateSelectionSummary();
}

function updateSelectionSummary() {
  selectionSummary.innerHTML = `
    <h3>Ready to Deploy</h3>
    <p>${selectedCharacter.name} selected for ${selectedLocation ? selectedLocation.name : "a mission"}.</p>
    <p><strong>Ability:</strong> ${selectedCharacter.abilities.join(" • ")}</p>
  `;
  if (startButton) {
    startButton.textContent = `Start ${selectedSelectedLocationLabel()}`;
  }
}

function selectedSelectedLocationLabel() {
  return selectedLocation ? selectedLocation.name : "Mission";
}

startButton.addEventListener("click", () => {
  if (selectedCharacter && selectedLocation) {
    startGame(selectedCharacter, selectedLocation);
  }
});

function selectLocation(locationId) {
  selectedLocation = LOCATIONS.find((loc) => loc.id === locationId) || LOCATIONS[0];
  renderMapNodes();
  updateSelectionSummary();
  updateStatus();
}

function getCharacterAvatarSVG(character) {
  if (character.id === "LUCY") {
    return `
      <svg viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="60" cy="60" r="54" fill="#2a1c3c" />
        <path d="M26 56 C28 34, 42 24, 60 24 C78 24, 92 34, 94 56 C96 72, 82 84, 68 90 C60 93, 52 93, 44 90 C30 84, 16 72, 26 56 Z" fill="#d070e6" />
        <path d="M36 54 C40 48, 50 44, 60 44 C70 44, 80 48, 84 54 C88 64, 78 70, 60 70 C42 70, 32 64, 36 54 Z" fill="#1d0f28" />
        <path d="M42 50 C45 46, 55 44, 60 44 C65 44, 75 46, 78 50" stroke="#ffd4ff" stroke-width="4" stroke-linecap="round" />
        <path d="M32 64 H88" stroke="#f5a8ff" stroke-width="8" stroke-linecap="round" opacity="0.6" />
        <circle cx="36" cy="44" r="4" fill="#fff" opacity="0.75" />
        <circle cx="84" cy="44" r="4" fill="#fff" opacity="0.75" />
      </svg>
    `;
  }
  if (character.id === "NYU") {
    return `
      <svg viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect width="120" height="120" rx="18" fill="#1b0b22" />
        <g transform="translate(12,10)">
          <ellipse cx="48" cy="44" rx="38" ry="40" fill="#ffb6dd" />
          <path d="M18 46 C22 36, 36 30, 48 30 C60 30, 74 36, 78 46 C80 58, 64 68, 48 72 C32 68, 20 58, 18 46 Z" fill="#2a1428" opacity="0.22" />
          <path d="M12 64 H84" stroke="#ffd1f5" stroke-width="6" stroke-linecap="round" opacity="0.6" />
          <circle cx="30" cy="40" r="4" fill="#fff" opacity="0.9" />
          <circle cx="66" cy="40" r="4" fill="#fff" opacity="0.9" />
          <rect x="34" y="52" width="28" height="6" rx="2" fill="#1e0d1b" />
        </g>
      </svg>
    `;
  }
  return `
    <svg viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="60" cy="60" r="54" fill="${character.accent}" opacity="0.28" />
      <circle cx="60" cy="60" r="30" fill="${character.color}" />
      <circle cx="60" cy="50" r="8" fill="#fff" opacity="0.9" />
      <circle cx="70" cy="50" r="5" fill="#fff" opacity="0.75" />
    </svg>
  `;
}

function renderMapNodes() {
  mapGrid.innerHTML = "";
  const size = mapCanvas.getBoundingClientRect();
  mapCanvas.width = size.width * window.devicePixelRatio;
  mapCanvas.height = size.height * window.devicePixelRatio;
  mapCtx.setTransform(window.devicePixelRatio, 0, 0, window.devicePixelRatio, 0, 0);

  drawMapLines();

  LOCATIONS.forEach((location) => {
    const node = document.createElement("div");
    node.className = `map-node${selectedLocation && selectedLocation.id === location.id ? " active" : ""}`;
    node.style.left = `${location.mapX}%`;
    node.style.top = `${location.mapY}%`;
    node.innerHTML = `
      <div class="map-node-info">
        <p class="map-node-name">${location.name}</p>
        <p class="map-node-desc">${location.description}</p>
      </div>
      <span class="map-node-badge">${location.id}</span>
    `;
    node.addEventListener("click", () => selectLocation(location.id));
    mapGrid.appendChild(node);
  });
}

function drawMapLines() {
  const width = mapCanvas.clientWidth;
  const height = mapCanvas.clientHeight;

  mapCtx.clearRect(0, 0, width, height);

  mapCtx.save();
  mapCtx.strokeStyle = "rgba(255, 255, 255, 0.04)";
  mapCtx.lineWidth = 1;
  for (let x = 0; x <= width; x += 40) {
    mapCtx.beginPath();
    mapCtx.moveTo(x, 0);
    mapCtx.lineTo(x, height);
    mapCtx.stroke();
  }
  for (let y = 0; y <= height; y += 40) {
    mapCtx.beginPath();
    mapCtx.moveTo(0, y);
    mapCtx.lineTo(width, y);
    mapCtx.stroke();
  }
  mapCtx.restore();

  mapCtx.save();
  mapCtx.strokeStyle = "rgba(247,187,84,0.45)";
  mapCtx.lineWidth = 2;
  mapCtx.setLineDash([10, 8]);
  mapCtx.shadowColor = "rgba(247,187,84,0.35)";
  mapCtx.shadowBlur = 14;

  LOCATIONS.forEach((location) => {
    if (!location.connections) return;
    location.connections.forEach((targetId) => {
      const target = LOCATIONS.find((loc) => loc.id === targetId);
      if (!target) return;
      const x1 = (location.mapX / 100) * width;
      const y1 = (location.mapY / 100) * height;
      const x2 = (target.mapX / 100) * width;
      const y2 = (target.mapY / 100) * height;
      const midX = (x1 + x2) / 2 + (y2 > y1 ? 18 : -18);
      const midY = (y1 + y2) / 2;
      mapCtx.beginPath();
      mapCtx.moveTo(x1, y1);
      mapCtx.quadraticCurveTo(midX, midY, x2, y2);
      mapCtx.stroke();
    });
  });

  mapCtx.restore();

  mapCtx.save();
  mapCtx.fillStyle = "rgba(247,187,84,0.22)";
  mapCtx.strokeStyle = "rgba(255,255,255,0.35)";
  mapCtx.lineWidth = 1.5;

  LOCATIONS.forEach((location) => {
    const x = (location.mapX / 100) * width;
    const y = (location.mapY / 100) * height;
    mapCtx.beginPath();
    mapCtx.arc(x, y, 10, 0, Math.PI * 2);
    mapCtx.fill();
    mapCtx.stroke();
    mapCtx.beginPath();
    mapCtx.arc(x, y, 4, 0, Math.PI * 2);
    mapCtx.fillStyle = "rgba(255,255,255,0.95)";
    mapCtx.fill();
  });

  if (selectedLocation) {
    const current = LOCATIONS.find((loc) => loc.id === selectedLocation.id);
    if (current) {
      const x = (current.mapX / 100) * width;
      const y = (current.mapY / 100) * height;
      mapCtx.beginPath();
      mapCtx.arc(x, y, 18, 0, Math.PI * 2);
      mapCtx.strokeStyle = "rgba(247,185,84,0.5)";
      mapCtx.lineWidth = 3;
      mapCtx.stroke();
    }
  }

  mapCtx.restore();
}

function renderCharacterCards() {
  characterGrid.innerHTML = "";
  CHARACTERS.forEach((character) => {
    const card = document.createElement("div");
    card.className = `character-card${selectedCharacter && selectedCharacter.id === character.id ? " active" : ""}`;
    card.dataset.id = character.id;

    const avatar = document.createElement("div");
    avatar.className = "character-avatar";
    avatar.innerHTML = getCharacterAvatarSVG(character);

    const swatch = document.createElement("div");
    swatch.className = "character-swatch";
    swatch.style.background = character.accent;
    swatch.textContent = character.name.charAt(0);

    const info = document.createElement("div");
    info.className = "character-info";
    info.innerHTML = `
      <h3>${character.name}</h3>
      <p>${character.title}</p>
      <p>${character.description}</p>
      <div class="character-mini">
        <strong>Traits:</strong>
        <ul>${character.traits.map((trait) => `<li>${trait}</li>`).join("")}</ul>
      </div>
      <div class="character-mini">
        <strong>Abilities:</strong>
        <ul>${character.abilities.map((ability) => `<li>${ability}</li>`).join("")}</ul>
      </div>
      <button type="button">Select ${character.name}</button>
    `;

    card.appendChild(avatar);
    card.appendChild(swatch);
    card.appendChild(info);
    card.addEventListener("click", () => selectCharacter(character));
    info.querySelector("button").addEventListener("click", (event) => {
      event.stopPropagation();
      selectCharacter(character);
      if (selectedLocation) {
        startGame(character, selectedLocation);
      }
    });
    characterGrid.appendChild(card);
  });
}

renderCharacterCards();
selectLocation(LOCATIONS[0].id);
selectCharacter(selectedCharacter);
updateStatus();
window.addEventListener("resize", renderMapNodes);
requestAnimationFrame(gameLoop);
