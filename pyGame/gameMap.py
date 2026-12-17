import math
import random
import pygame
import mapIsland as mi

TILE = 64                  # tamanho de cada tile (px)
SCALE = 64 / 9             # 1 px da imagem da ideia = SCALE px no jogo
WATER_ANIM_MS = 150        # velocidade da ondulação da água
BIG_TREE_SCALE = 3         # tamanho das árvores gigantes (x vezes a árvore normal)
SEA_COLOR = (39, 108, 180)
DEBUG_HITBOXES = False     # põe True para ver as hitboxes a vermelho

# Função para carregar imagens com fallback caso não exista
def _load(path, size=None):
    try:
        img = pygame.image.load(path).convert_alpha()
    except (pygame.error, FileNotFoundError):
        img = pygame.Surface(size or (64, 64), pygame.SRCALPHA)
        img.fill((255, 0, 255))
        return img
    if size:
        img = pygame.transform.scale(img, size)
    return img

# Função para carregar imagens com fallback caso não exista, e redimensionar mantendo proporção
def _loadSprite(path, width):
    candidates = [path]
    if path.endswith(".webp"):
        candidates.append(path[:-5] + ".png")
    last = None
    for p in candidates:
        try:
            img = pygame.image.load(p).convert_alpha()
            height = round(img.get_height() * width / img.get_width())
            return pygame.transform.smoothscale(img, (width, height))

        except (pygame.error, FileNotFoundError) as e:
            last = e

    img = pygame.Surface((width, round(width * 1.3)), pygame.SRCALPHA)
    img.fill((255, 0, 255, 200))
    return img


# Função para obter a imagem e as proporções de um objeto
def _prop(img):
    box = img.get_bounding_rect()
    return img, img.get_width() // 2, box.bottom

# Classe que representa o mapa do jogo
class GameMap:
    def __init__(self, folder="assets/map", seed=1234):
        self.seed = seed
        self.rows = len(mi.ISLAND_ROWS)
        self.cols = len(mi.ISLAND_ROWS[0])
        self.width = self.cols * TILE
        self.height = self.rows * TILE
        self.grass = _load(f"{folder}/ground/grass_tile.png", (TILE, TILE))
        self.waterFrames = []
        for i in range(8):
            frame = _load(f"{folder}/water/0{i}.png").copy()
            frame.fill((100, 150, 245, 255), special_flags=pygame.BLEND_RGBA_MULT)
            self.waterFrames.append(frame)

        self.treeKinds = [(_prop(_load(f"{folder}/tree/0{i}.png")), (40, 22)) for i in range(4)]
        bigColl = (40 * BIG_TREE_SCALE, 22 * BIG_TREE_SCALE)
        self.bigTreeKinds = []
        for i in range(4):
            img = _load(f"{folder}/tree/0{i}.png")
            img = pygame.transform.scale(img, (img.get_width() * BIG_TREE_SCALE, img.get_height() * BIG_TREE_SCALE))
            self.bigTreeKinds.append((_prop(img), bigColl))

        self.mushroomKinds = [(_prop(_load(f"{folder}/mushroom/mushroom_0{i}.png")), None) for i in range(1, 4)]
        self.smallStoneKinds = [(_prop(_load(f"{folder}/stone/stone_0{i}.png")), None) for i in range(1, 3)]
        self._buildLevel(folder)

    #
    def tileAt(self, col, row):
        if 0 <= col < self.cols and 0 <= row < self.rows:
            return mi.ISLAND_ROWS[row][col]
        return "W"

    # Função para construir o mapa com base nos dados fornecidos
    def _buildLevel(self, folder):
        self.props = {}
        self.colliders = {}
        kinds = {"T": self.treeKinds, "B": self.bigTreeKinds,
                 "m": self.mushroomKinds, "s": self.smallStoneKinds}

        for row in range(self.rows):
            for col in range(self.cols):
                ch = mi.ISLAND_ROWS[row][col]
                if ch not in kinds:
                    continue

                rng = random.Random(f"{self.seed}:{col}:{row}")
                (img, ax, ay), collSize = rng.choice(kinds[ch])
                if ch == "B":
                    jx = jy = 0

                elif ch in "ms":
                    jx, jy = rng.randint(-14, 14), rng.randint(-14, 4)

                else:
                    jx, jy = rng.randint(-12, 12), rng.randint(-6, 6)

                x = col * TILE + TILE // 2 + jx
                y = row * TILE + TILE - 6 + jy
                self.props[(col, row)] = [(x, y, img, ax, ay)]
                if collSize:
                    self.colliders[(col, row)] = [pygame.Rect(x - collSize[0] // 2, y - collSize[1], collSize[0], collSize[1])]

        self.landmarks = []
        self.landmarkColliders = []
        self.landmarkRects = []
        for fileName, ix, iy, width, colW, colD in mi.LANDMARKS:
            img = _loadSprite(f"{folder}/houses/{fileName}", width)
            x, y = ix * SCALE, iy * SCALE
            self.landmarks.append((y, img, (x - img.get_width() / 2, y - img.get_height())))
            self.landmarkRects.append(pygame.Rect(int(x - img.get_width() / 2), int(y - img.get_height()), img.get_width(), img.get_height()))
            cw, cd = int(img.get_width() * colW), int(img.get_width() * colD)
            self.landmarkColliders.append(pygame.Rect(int(x - cw / 2), int(y - cd), cw, cd))

        self.spawn = (mi.SPAWN_IMG[0] * SCALE, mi.SPAWN_IMG[1] * SCALE)

    # Função para obter o ponto de spawn do jogador
    def spawnPoint(self, spriteHeight=150):
        return (self.spawn[0], self.spawn[1] - spriteHeight / 2)

    # Função para obter a posição fixa dos inimigos no mapa
    def fixedEnemySpawn(self, enemyName):
        pos = getattr(mi, "ENEMY_FIXED_SPAWNS", {}).get(enemyName)
        return None if pos is None else (pos[0] * SCALE, pos[1] * SCALE)

    # Função para encontrar uma posição livre no mapa
    def randomFreePosition(self, around, radius=1500, awayFrom=None, minDist=0, tries=500, footprint=(80, 50), spriteHeight=0):
        rng = random.Random()
        for _ in range(tries):
            x = around[0] + rng.randint(-radius, radius)
            y = around[1] + rng.randint(-radius, radius)
            probe = pygame.Rect(0, 0, int(footprint[0]), int(footprint[1]))
            probe.midbottom = (int(x), int(y + spriteHeight / 2))
            if self.collides(probe) or self.isInWater(probe.midbottom):
                continue

            if any(r.colliderect(probe) for r in self.landmarkRects):
                continue

            if awayFrom and math.hypot(x - awayFrom[0], y - awayFrom[1]) < minDist:
                continue

            return (x, y)

        return (around[0], around[1])

    # Função para verificar se um retângulo colide com o mapa
    def collides(self, rect):
        for c in self.landmarkColliders:
            if c.colliderect(rect):
                return True

        c0, c1 = rect.left // TILE, (rect.right - 1) // TILE
        r0, r1 = rect.top // TILE, (rect.bottom - 1) // TILE
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if self.tileAt(c, r) == "W":
                    return True

        for r in range(r0 - 1, r1 + 2):
            for c in range(c0 - 1, c1 + 2):
                for coll in self.colliders.get((c, r), ()):
                    if coll.colliderect(rect):
                        return True

        return False

    # Função para verificar se um ponto está na água
    def isInWater(self, point):
        return self.tileAt(int(point[0]) // TILE, int(point[1]) // TILE) == "L"

    def draw(self, screen, camX, camY, sprites=()):
        camX, camY = int(camX), int(camY)
        w, h = screen.get_size()
        c0, c1 = camX // TILE, (camX + w) // TILE
        r0, r1 = camY // TILE, (camY + h) // TILE
        frameBase = pygame.time.get_ticks() // WATER_ANIM_MS
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                sx, sy = c * TILE - camX, r * TILE - camY
                if self.tileAt(c, r) in "WL":
                    screen.fill(SEA_COLOR, (sx, sy, TILE, TILE))

                else:
                    screen.blit(self.grass, (sx, sy))

        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if self.tileAt(c, r) in "WL" and (c * 7 + r * 13) % 7 == 0 and all(
                        self.tileAt(c + dc, r + dr) in "WL" for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))):

                    frame = self.waterFrames[(frameBase + c * 7 + r * 3) % len(self.waterFrames)]
                    screen.blit(frame, (c * TILE + TILE // 2 - frame.get_width() // 2 - camX,
                                        r * TILE + TILE // 2 - frame.get_height() // 2 - camY))

        drawList = []
        for r in range(max(0, r0 - 1), min(self.rows, r1 + 12)):
            for c in range(max(0, c0 - 4), min(self.cols, c1 + 5)):
                for x, y, img, ax, ay in self.props.get((c, r), ()):
                    sx, sy = x - ax - camX, y - ay - camY
                    if -img.get_width() < sx < w and -img.get_height() < sy < h:
                        drawList.append((y, img, (sx, sy)))

        for yBase, img, (wx, wy) in self.landmarks:
            sx, sy = wx - camX, wy - camY
            if -img.get_width() < sx < w and -img.get_height() < sy < h:
                drawList.append((yBase, img, (sx, sy)))

        for s in sprites:
            drawList.append((s.rect.bottom + camY, s.image, s.rect.topleft))

        drawList.sort(key=lambda item: item[0])
        for _, img, pos in drawList:
            screen.blit(img, pos)

        if DEBUG_HITBOXES:
            rects = list(self.landmarkColliders)
            for lst in self.colliders.values():
                rects += lst

            for rc in rects:
                pygame.draw.rect(screen, (255, 0, 0), (rc.x - camX, rc.y - camY, rc.w, rc.h), 2)