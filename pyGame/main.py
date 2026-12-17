import pygame
import random
import json
import copy
import glob
import math
import os
import re

# Imports de outros ficheiros
from player import Player
from enemy import *
from gameMap import GameMap

pygame.init()

# --- Variáveis globais e constantes ---
# Cores
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (70, 70, 70)
WHITE = (255, 255, 255)
BLACK = (20, 20, 30)
BROWN = (139, 69, 19)

# Resoluções
resolutionHD = (1280, 720)
resolutionFullHD = (1920, 1080)
resolutionQuadHD = (2560, 1440)
currentResolution = resolutionFullHD

# Dados Base do Save
DEFAULT_SAVE_DATA = {
    "player_stats": {
        "health": 100,
        "xp": 0,
        "max_hp": 100,
        "attack_val": 1.0
    },
    "player_habilities": {
        "Slash": 10,
        "Punch": 10
    },
    "player_current_habilities": {
        "Slash": 10,
        "Punch": 10
    },
    "defeated_enemies": []
}

SAVE_FOLDER = "gameData"
MAX_SAVES_LISTED = 5
MAX_EQUIPPED = 4

# Spawns de inimigos
ENEMY_MARGIN = 40
MIN_DIST_FROM_PLAYER = 600

# --- Variáveis globais do jogo ---
# Estados do Jogo
gameState = "Menu Principal"
previousGameState = None
running = True

# Turnos da Batalha
playerTurn = True
enemyTurn = False
canClick = True
enemyAttackTiemr = 0

# Listas e Variáveis Temporárias
defeatedEnemies = set()
saveDataFile = None
saveEntries = []
menuMsg = ""
colidedEnemies = []
inventoryButtons = []
inventoryMsg = ""
inventoryMsgTimer = 0
inventoryScrollY = 0
currentHability = None
habilityButtons = []

# Detetar classes de inimigos automaticamente
allEnemies = enemy.__subclasses__()

# --- Funções do Jogo ---
# Função ir buscar os dados do save e aplicar ao jogador
def applyData(player, data):
    base = copy.deepcopy(DEFAULT_SAVE_DATA)
    stats = {**base["player_stats"], **data.get("player_stats", {})}
    player.maxHp = stats["max_hp"]
    player.actualHp = stats["health"]
    player.xpLevel = stats["xp"]
    player.attackMultiplier = stats["attack_val"]
    player.habilities = dict(data.get("player_habilities", base["player_habilities"]))
    player.currentHabilties = dict(data.get("player_current_habilities", base["player_current_habilities"]))
    if not player.currentHabilties:
        player.currentHabilties = dict(base["player_current_habilities"])
    if player.actualHp <= 0:
        player.actualHp = player.maxHp
    player.actualHp = min(player.actualHp, player.maxHp)
    defeatedEnemies.clear()
    defeatedEnemies.update(data.get("defeated_enemies", []))

# Função para escrever os dados do save num ficheiro
def writeSaveFile(file_path, data):
    os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as saveFile:
        json.dump(data, saveFile, indent=4)

# Função para carregar os dados do save de um ficheiro
def loadGameData(player, file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as saveFile:
            data = json.load(saveFile)
        applyData(player, data)
        return data
    except FileNotFoundError:
        return None
    except (json.JSONDecodeError, AttributeError, TypeError, ValueError):
        return None

# Função para salvar os dados do jogo num ficheiro
def saveGameData(player):
    if saveDataFile is None:
        return
    data_to_save = {
        "player_stats": {
            "health": player.actualHp,
            "xp": player.xpLevel,
            "max_hp": player.maxHp,
            "attack_val": player.attackMultiplier
        },
        "player_habilities": player.habilities,
        "player_current_habilities": player.currentHabilties,
        "defeated_enemies": sorted(defeatedEnemies)
    }
    try:
        writeSaveFile(saveDataFile, data_to_save)
        print(f"Jogo salvo com sucesso em {saveDataFile}!")
    except Exception as e:
        print(f"Erro ao salvar o jogo: {e}")

# Função para extrair o número do save a partir do nome do ficheiro
def saveNumber(file_path):
    m = re.search(r"saveData(\d+)\.txt$", os.path.basename(file_path))
    return int(m.group(1)) if m else None

# Função para listar os ficheiros de save
def listSaveFiles():
    files = [f for f in glob.glob(f"{SAVE_FOLDER}/saveData*.txt") if saveNumber(f) is not None]
    return sorted(files, key=saveNumber)

# Função para gerar um resumo do save
def saveSummary(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            d = json.load(f)
        st = d["player_stats"]
        return f"Vida {st['health']}/{st['max_hp']}  |  XP {st['xp']}  |  Inimigos derrotados: {len(d.get('defeated_enemies', []))}"
    except Exception:
        return "(ficheiro inválido)"

# Função para criar um novo save
def createNewSave():
    numbers = [saveNumber(f) for f in listSaveFiles()]
    path = f"{SAVE_FOLDER}/saveData{max(numbers, default=0) + 1}.txt"
    writeSaveFile(path, DEFAULT_SAVE_DATA)
    return path

# Função para curar o jogador
def healHp(player, defeatedEnemyXp):
    i = int((defeatedEnemyXp / 5) * 10)
    player.actualHp += i
    if player.actualHp > player.maxHp:
        player.actualHp = player.maxHp

# Função para verificar se subiu de nível
def checkForLevelUp(player):
    if player.xpLevel >= 100:
        player.xpLevel -= 100
        player.maxHp += 20
        player.actualHp = player.maxHp
        player.attackMultiplier += 0.25
        print("LEVEL UP!!")

# Função para multiplicar o dano do jogador com base no multiplicador
def multiplyDamage(damage, multiplier):
    return int(damage * multiplier)

# Função para sincronizar habilidades do jogador
def syncHabilities(player):
    for name, dmg in player.currentHabilties.items():
        player.habilities.setdefault(name, dmg)

# Funções para equipar habilidades
def equipHability(player, name):
    if name in player.currentHabilties:
        return ""
    if len(player.currentHabilties) >= MAX_EQUIPPED:
        return f"Só podes equipar {MAX_EQUIPPED} habilidades."
    player.currentHabilties[name] = player.habilities[name]
    saveGameData(player)
    return ""

# Função para desquipar habilidades
def unequipHability(player, name):
    if len(player.currentHabilties) <= 1:
        return "Tens de ter pelo menos 1 habilidade equipada."
    player.currentHabilties.pop(name, None)
    saveGameData(player)
    return ""

# Função para calcular a hitbox dos pés do jogador
def feetRect(pos, playerObj=None):
    r = pygame.Rect(0, 0, 50, 30)
    altura = playerObj.rect.height if playerObj else 64
    r.midbottom = (pos[0], pos[1] + altura / 2)
    return r

# Função para calcular a área de colisão de um inimigo
def enemyArea(x, y, width, height):
    r = pygame.Rect(0, 0, width, height)
    r.center = (int(x), int(y))
    return r.inflate(ENEMY_MARGIN, ENEMY_MARGIN)

# Função para gerar posições aleatórias para inimigos
def generateEnemyRandomPosition():
    spawn_jogador = gameMap.spawnPoint(playerGame.rect.height)
    ocupados = []
    inimigos = []
    for ClasseInimigo in allEnemies:
        inimigo_temp = ClasseInimigo(0, 0)
        if inimigo_temp.name in defeatedEnemies:
            continue
        inimigos.append((ClasseInimigo, inimigo_temp))

    for ClasseInimigo, temp in inimigos:
        pos_fixa = gameMap.fixedEnemySpawn(temp.name)
        if pos_fixa is None:
            continue
        novo = ClasseInimigo(pos_fixa[0], pos_fixa[1])
        ocupados.append(enemyArea(pos_fixa[0], pos_fixa[1], temp.rect.width, temp.rect.height))
        allSprites.add(novo)
        enemyGroup.add(novo)

    for ClasseInimigo, temp in inimigos:
        if gameMap.fixedEnemySpawn(temp.name) is not None:
            continue
        largura, altura = temp.rect.width, temp.rect.height
        posicao = None
        for tentativa in range(100):
            x, y = gameMap.randomFreePosition(
                around=spawn_jogador,
                radius=2000 + tentativa * 40,
                awayFrom=spawn_jogador,
                minDist=MIN_DIST_FROM_PLAYER,
                spriteHeight=altura
            )
            if math.hypot(x - spawn_jogador[0], y - spawn_jogador[1]) < MIN_DIST_FROM_PLAYER:
                continue
            area = enemyArea(x, y, largura, altura)
            if any(area.colliderect(o) for o in ocupados):
                continue
            posicao = (x, y)
            ocupados.append(area)
            break

        if posicao is None:
            continue

        novo = ClasseInimigo(posicao[0], posicao[1])
        allSprites.add(novo)
        enemyGroup.add(novo)

# Função para reiniciar o mundo do jogo
def resetWorld():
    global playerTurn, enemyTurn, canClick, enemyAttackTiemr, currentHability
    allSprites.empty()
    enemyGroup.empty()
    allSprites.add(playerGame)
    start_x, start_y = gameMap.spawnPoint(playerGame.rect.height)
    playerWorldPos[0] = start_x
    playerWorldPos[1] = start_y
    colidedEnemies.clear()
    mahoragaMemory.clear()
    playerTurn = True
    enemyTurn = False
    canClick = True
    enemyAttackTiemr = 0
    currentHability = None
    generateEnemyRandomPosition()

# Função para iniciar o jogo
def startGame(file_path):
    global saveDataFile, gameState, menuMsg
    if not os.path.exists(file_path):
        writeSaveFile(file_path, DEFAULT_SAVE_DATA)
    if loadGameData(playerGame, file_path) is None:
        menuMsg = f"Não foi possível carregar {os.path.basename(file_path)} (ficheiro inválido)."
        return False
    menuMsg = ""
    saveDataFile = file_path
    syncHabilities(playerGame)
    resetWorld()
    gameState = "mapRoaming"
    return True

# Função para reiniciar o jogo com os dados originais
def resetToDefault():
    global gameState
    applyData(playerGame, copy.deepcopy(DEFAULT_SAVE_DATA))
    saveGameData(playerGame)
    resetWorld()
    gameState = "mapRoaming"

# Função para atualizar a lista de saves
def refreshSaveList():
    global saveEntries
    saveEntries = [(f, saveSummary(f)) for f in listSaveFiles()[:MAX_SAVES_LISTED]]

# Função para salvar o menu
def saveMenuRects():
    top = centerY - 220
    w = 560
    saves = [pygame.Rect(centerX - w // 2, top + i * 70, w, 60) for i in range(len(saveEntries))]
    y = top + len(saveEntries) * 70
    new = None
    if len(listSaveFiles()) < MAX_SAVES_LISTED:
        new = pygame.Rect(centerX - w // 2, y, w, 60)
        y += 70
    back = pygame.Rect(centerX - w // 2, y, w, 60)
    return {"saves": saves, "new": new, "back": back, "top": top}

# Função para criar o menu de Game Over
def gameOverButtons():
    return {
        "Recomeçar (dados originais)": pygame.Rect(centerX - 230, centerY - 60, 460, 60),
        "Carregar último save": pygame.Rect(centerX - 230, centerY + 20, 460, 60),
        "Menu Principal": pygame.Rect(centerX - 230, centerY + 100, 460, 60)
    }

# Função para criar a hitbox do inventário
def inventoryBackRect():
    return pygame.Rect(centerX - 480, 60, 140, 44)

# Função para alterar a resolução do jogo e redimensionar os elementos da UI
def changeResolution(new_res):
    global currentResolution, screen, centerX, centerY
    global botoes_menu, botoes_menu_opcoes, botoes_menu_pausa, menu_bg, battle_bg
    currentResolution = new_res
    screen = pygame.display.set_mode(currentResolution)
    centerX = currentResolution[0] // 2
    centerY = currentResolution[1] // 2
    botoes_menu["Jogar"].center = (centerX, centerY - 10)
    botoes_menu["Opções"].center = (centerX, centerY + 70)
    botoes_menu["Sair"].center = (centerX, centerY + 150)
    botoes_menu_opcoes["ResolutionHD"].center = (centerX, centerY - 90)
    botoes_menu_opcoes["ResolutionFullHD"].center = (centerX, centerY - 10)
    botoes_menu_opcoes["ResolutionQuadHD"].center = (centerX, centerY + 70)
    botoes_menu_opcoes["Voltar"].center = (centerX, centerY + 150)
    botoes_menu_pausa["Retomar"].center = (centerX, centerY - 10)
    botoes_menu_pausa["Inventário"].center = (centerX, centerY - 90)
    botoes_menu_pausa["Menu Principal"].center = (centerX, centerY + 70)

    try:
        mnBg = pygame.image.load("assets/map/menuBackground.png").convert()
        btlBg = pygame.image.load("assets/map/battleBackground.png").convert()
        menu_bg = pygame.transform.scale(mnBg, currentResolution)
        battle_bg = pygame.transform.scale(btlBg, currentResolution)
    except FileNotFoundError:
        menu_bg = pygame.Surface(currentResolution)
        menu_bg.fill(RED)
        battle_bg = pygame.Surface(currentResolution)
        battle_bg.fill((30, 30, 30))


# Função para a IA do Mahoraga
mahoragaMemory = {}
def mahoragaAi(habilityName, habilityDamage):
    if habilityName not in mahoragaMemory:
        mahoragaMemory[habilityName] = 1
        return habilityDamage
    else:
        mahoragaMemory[habilityName] += 1
        timesUsed = mahoragaMemory[habilityName]
        if timesUsed == 2:
            print(f"Mahoraga está a adaptar-se a {habilityName}...")
            return int(habilityDamage / 2)
        elif timesUsed >= 3:
            print(f"Mahoraga adaptou-se completamente a {habilityName}!")
            return 0


# --- Configuração inicial do Pygame ---
# Configuração da tela e do relógio
screen = pygame.display.set_mode(currentResolution)
pygame.display.set_caption('Skill Hunting')
clock = pygame.time.Clock()

# Definir o centro da tela para posicionar os elementos do menu
centerX = currentResolution[0] // 2
centerY = currentResolution[1] // 2


# Botões do menu principal, opções e pausa
botoes_menu = {
    "Jogar": pygame.Rect(centerX - 150, centerY - 40, 300, 60),
    "Opções": pygame.Rect(centerX - 150, centerY + 40, 300, 60),
    "Sair": pygame.Rect(centerX - 150, centerY + 120, 300, 60)
}

botoes_menu_opcoes = {
    "ResolutionHD": pygame.Rect(centerX - 150, centerY - 120, 300, 60),
    "ResolutionFullHD": pygame.Rect(centerX - 150, centerY - 40, 300, 60),
    "ResolutionQuadHD": pygame.Rect(centerX - 150, centerY + 40, 300, 60),
    "Voltar": pygame.Rect(centerX - 150, centerY + 120, 300, 60)
}

botoes_menu_pausa = {
    "Retomar": pygame.Rect(centerX - 150, centerY - 40, 300, 60),
    "Inventário": pygame.Rect(centerX - 150, centerY - 120, 300, 60),
    "Menu Principal": pygame.Rect(centerX - 150, centerY + 40, 300, 60)
}

# Inicializar fontes
pygame.font.init()
fonte = pygame.font.SysFont(None, 36)
fonte_titulo = pygame.font.SysFont(None, 80)
fonte_botao = pygame.font.SysFont(None, 40)
fonte_pequena = pygame.font.SysFont(None, 26)

# Carregar imagens de fundo e redimensionar para a resolução atual
try:
    board_img = pygame.image.load("assets/map/woddenBoard.png").convert_alpha()
    mnBg = pygame.image.load("assets/map/menuBackground.png").convert()
    btlBg = pygame.image.load("assets/map/battleBackground.png").convert()

    titulo_board = pygame.transform.scale(board_img, (600, 150))
    menu_bg = pygame.transform.scale(mnBg, currentResolution)
    battle_bg = pygame.transform.scale(btlBg, currentResolution)
except FileNotFoundError:
    print("Imagens de fundo não encontradas.")
    titulo_board = pygame.Surface((600, 150))
    titulo_board.fill(BROWN)

    menu_bg = pygame.Surface(currentResolution)
    menu_bg.fill(RED)

    battle_bg = pygame.Surface(currentResolution)
    battle_bg.fill((30, 30, 30))

# Inicializar grupos de sprites
allSprites = pygame.sprite.Group()
enemyGroup = pygame.sprite.Group()
gameMap = GameMap("assets/map", seed=1234)
playerGame = Player(centerX, centerY, 100, 10, 0)
allSprites.add(playerGame)

# Gerar posição inicial do jogador e definir a velocidade
start_x, start_y = gameMap.spawnPoint(playerGame.rect.height)
playerWorldPos = [start_x, start_y]
speed = 5

# Aplicar os dados do save padrão ao jogador
applyData(playerGame, copy.deepcopy(DEFAULT_SAVE_DATA))

# --- Loop principal do jogo ---
while running:
    rato = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Eventos de teclado
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and gameState == "Inventario":
                gameState = "Menu Pausa"
            if event.key == pygame.K_ESCAPE and gameState == "opcoes":
                gameState = "Menu Principal"
            if event.key == pygame.K_ESCAPE and gameState == "Selecionar Save":
                gameState = "Menu Principal"
            if event.key == pygame.K_ESCAPE and ((gameState == "battle") or (gameState == "mapRoaming")):
                previousGameState = gameState
                gameState = "Menu Pausa"

        # Eventos do scroll
        if event.type == pygame.MOUSEWHEEL and gameState == "Inventario":
            inventoryScrollY += event.y * 30
            if inventoryScrollY > 0:
                inventoryScrollY = 0

        # Eventos de clique do rato
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if gameState == "Menu Principal":
                for nome, rect in botoes_menu.items():
                    if rect.collidepoint(event.pos):
                        if nome == "Jogar":
                            refreshSaveList()
                            menuMsg = ""
                            gameState = "Selecionar Save"
                        elif nome == "Opções":
                            gameState = "opcoes"
                        elif nome == "Sair":
                            running = False

            # Estado de opções
            elif gameState == "opcoes":
                for nome, rect in botoes_menu_opcoes.items():
                    if rect.collidepoint(event.pos):
                        if nome == "Voltar":
                            gameState = "Menu Principal"
                        elif nome == "ResolutionHD":
                            changeResolution(resolutionHD)
                        elif nome == "ResolutionFullHD":
                            changeResolution(resolutionFullHD)
                        elif nome == "ResolutionQuadHD":
                            changeResolution(resolutionQuadHD)

            # Estado de pausa
            elif gameState == "Menu Pausa":
                for nome, rect in botoes_menu_pausa.items():
                    if rect.collidepoint(event.pos):
                        if nome == "Retomar":
                            gameState = previousGameState
                        elif nome == "Inventário":
                            gameState = "Inventario"
                        elif nome == "Menu Principal":
                            gameState = "Menu Principal"

            # Estado de inventário
            elif gameState == "Inventario":
                if inventoryBackRect().collidepoint(event.pos):
                    gameState = "Menu Pausa"
                for buttonRect, habName, isEquipped in inventoryButtons:
                    if buttonRect.collidepoint(event.pos):
                        if isEquipped:
                            inventoryMsg = unequipHability(playerGame, habName)
                        else:
                            inventoryMsg = equipHability(playerGame, habName)
                        inventoryMsgTimer = 180
                        break

            # Estado de seleção de save
            elif gameState == "Selecionar Save":
                rects = saveMenuRects()
                for i, (savePath, _) in enumerate(saveEntries):
                    if rects["saves"][i].collidepoint(event.pos):
                        startGame(savePath)
                        break
                else:
                    if rects["new"] is not None and rects["new"].collidepoint(event.pos):
                        startGame(createNewSave())
                    elif rects["back"].collidepoint(event.pos):
                        gameState = "Menu Principal"

            # Estado de game over
            elif gameState == "Game Over":
                for nome, rect in gameOverButtons().items():
                    if rect.collidepoint(event.pos):
                        if nome == "Recomeçar (dados originais)":
                            resetToDefault()
                        elif nome == "Carregar último save":
                            startGame(saveDataFile)
                        elif nome == "Menu Principal":
                            gameState = "Menu Principal"
                        break

            # Estado de batalha
            elif gameState == "battle" and playerTurn and canClick:
                clicked_hability = False
                for buttonRect, habilityName in habilityButtons:
                    if buttonRect.collidepoint(event.pos):
                        clicked_hability = True
                        currentHability = habilityName
                        dattackDamage = multiplyDamage(playerGame.currentHabilties[currentHability], playerGame.attackMultiplier)
                        if colidedEnemies[0].name == "Mahoraga":
                            dattackDamage = mahoragaAi(currentHability, dattackDamage)

                        colidedEnemies[0].actualHp -= dattackDamage
                        if colidedEnemies[0].actualHp > 0:
                            playerTurn = False
                            enemyTurn = True
                        else:
                            enemyTurn = True

                if not clicked_hability:
                    pos_y_fugir = 150 + (len(playerGame.currentHabilties) * 50) + 20
                    botao_correr_rect = pygame.Rect(20, pos_y_fugir, 300, 40)
                    if botao_correr_rect.collidepoint(event.pos):
                        gameState = "mapRoaming"
                        x_spawn, y_spawn = gameMap.spawnPoint(playerGame.rect.height)
                        playerWorldPos[0] = x_spawn
                        playerWorldPos[1] = y_spawn
                        colidedEnemies.clear()
                        playerTurn = True

    # Mover o jogador no mapa
    keys = pygame.key.get_pressed()
    if gameState == "mapRoaming":
        feet = feetRect(playerWorldPos, playerGame)
        currentSpeed = speed * 0.5 if gameMap.isInWater(feet.midbottom) else speed
        dx = (keys[pygame.K_d] - keys[pygame.K_a]) * currentSpeed
        dy = (keys[pygame.K_s] - keys[pygame.K_w]) * currentSpeed
        if not gameMap.collides(feetRect([playerWorldPos[0] + dx, playerWorldPos[1]], playerGame)):
            playerWorldPos[0] += dx
        if not gameMap.collides(feetRect([playerWorldPos[0], playerWorldPos[1] + dy], playerGame)):
            playerWorldPos[1] += dy

        playerGame.rect.center = (centerX, centerY)
        cameraX = playerWorldPos[0] - centerX
        cameraY = playerWorldPos[1] - centerY
        for enemy in enemyGroup:
            new_x_screen = enemy.worldPos[0] - cameraX
            new_y_screen = enemy.worldPos[1] - cameraY
            enemy.rect.center = (new_x_screen, new_y_screen)

        allSprites.update()
        colidedEnemies = pygame.sprite.spritecollide(playerGame, enemyGroup, False)
        if len(colidedEnemies) > 0:
            gameState = "battle"

        gameMap.draw(screen, cameraX, cameraY, allSprites)

    # Renderização dos menus
    if gameState == "Menu Principal":
        screen.blit(menu_bg, (0, 0))
        rect_board = titulo_board.get_rect(center=(centerX, centerY - 130))
        screen.blit(titulo_board, rect_board)
        titulo = fonte_titulo.render("SKILL HUNTING", True, BLACK)
        screen.blit(titulo, titulo.get_rect(center=(centerX, centerY - 130)))
        for nome, rect in botoes_menu.items():
            corRetangulo = BLACK if rect.collidepoint(rato) else WHITE
            corTexto = WHITE if rect.collidepoint(rato) else BLACK
            pygame.draw.rect(screen, corRetangulo, rect, border_radius=12)
            texto = fonte_botao.render(nome, True, corTexto)
            screen.blit(texto, texto.get_rect(center=rect.center))

    # Renderização do menu de opções
    elif gameState == "opcoes":
        screen.blit(menu_bg, (0, 0))
        titulo = fonte_titulo.render("Opções", True, WHITE)
        screen.blit(titulo, titulo.get_rect(center=(centerX, centerY - 200)))
        for nome, rect in botoes_menu_opcoes.items():
            corRetangulo = BLACK if rect.collidepoint(rato) else WHITE
            corTexto = WHITE if rect.collidepoint(rato) else BLACK
            pygame.draw.rect(screen, corRetangulo, rect, border_radius=12)
            texto = fonte_botao.render(nome, True, corTexto)
            screen.blit(texto, texto.get_rect(center=rect.center))

    # Renderização do menu de pausa
    elif gameState == "Menu Pausa":
        screen.blit(menu_bg, (0, 0))
        titulo = fonte_titulo.render("Menu Pausa", True, WHITE)
        screen.blit(titulo, titulo.get_rect(center=(centerX, centerY - 200)))
        for nome, rect in botoes_menu_pausa.items():
            corRetangulo = BLACK if rect.collidepoint(rato) else WHITE
            corTexto = WHITE if rect.collidepoint(rato) else BLACK
            pygame.draw.rect(screen, corRetangulo, rect, border_radius=12)
            texto = fonte_botao.render(nome, True, corTexto)
            screen.blit(texto, texto.get_rect(center=rect.center))

    # Renderização do menu de seleção de save
    elif gameState == "Selecionar Save":
        screen.blit(menu_bg, (0, 0))
        rects = saveMenuRects()
        titulo = fonte_titulo.render("Escolher Save", True, WHITE)
        screen.blit(titulo, titulo.get_rect(center=(centerX, rects["top"] - 50)))
        for (savePath, resumo), rect in zip(saveEntries, rects["saves"]):
            hover = rect.collidepoint(rato)
            pygame.draw.rect(screen, BLACK if hover else WHITE, rect, border_radius=12)
            cor = WHITE if hover else BLACK
            screen.blit(fonte.render(os.path.basename(savePath), True, cor), (rect.x + 20, rect.y + 8))
            screen.blit(fonte_pequena.render(resumo, True, cor), (rect.x + 20, rect.y + 37))

        for nome, rect in (("+ Novo save", rects["new"]), ("Voltar", rects["back"])):
            if rect is None:
                continue
            hover = rect.collidepoint(rato)
            pygame.draw.rect(screen, BLACK if hover else WHITE, rect, border_radius=12)
            texto = fonte_botao.render(nome, True, WHITE if hover else BLACK)
            screen.blit(texto, texto.get_rect(center=rect.center))

        if menuMsg:
            msg = fonte.render(menuMsg, True, RED)
            screen.blit(msg, msg.get_rect(center=(centerX, currentResolution[1] - 40)))

    # Renderização do menu de Game Over
    elif gameState == "Game Over":
        screen.blit(battle_bg, (0, 0))
        veil = pygame.Surface(currentResolution, pygame.SRCALPHA)
        veil.fill((0, 0, 0, 170))
        screen.blit(veil, (0, 0))
        titulo = fonte_titulo.render("GAME OVER", True, RED)
        screen.blit(titulo, titulo.get_rect(center=(centerX, centerY - 190)))
        sub = fonte.render("Foste derrotado...", True, WHITE)
        screen.blit(sub, sub.get_rect(center=(centerX, centerY - 120)))
        for nome, rect in gameOverButtons().items():
            hover = rect.collidepoint(rato)
            pygame.draw.rect(screen, BLACK if hover else WHITE, rect, border_radius=12)
            texto = fonte_botao.render(nome, True, WHITE if hover else BLACK)
            screen.blit(texto, texto.get_rect(center=rect.center))

    # Renderização do inventário
    elif gameState == "Inventario":
        screen.blit(menu_bg, (0, 0))
        panel = pygame.Surface((1000, currentResolution[1] - 80), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 170))
        screen.blit(panel, panel.get_rect(midtop=(centerX, 40)))
        titulo = fonte_titulo.render("Inventário", True, WHITE)
        screen.blit(titulo, titulo.get_rect(center=(centerX, 80)))
        rectVoltar = inventoryBackRect()
        corVoltar = BLACK if rectVoltar.collidepoint(rato) else WHITE
        pygame.draw.rect(screen, corVoltar, rectVoltar, border_radius=12)
        textoVoltar = fonte.render("Voltar", True, WHITE if rectVoltar.collidepoint(rato) else BLACK)
        screen.blit(textoVoltar, textoVoltar.get_rect(center=rectVoltar.center))
        hpRatio = max(0, min(1, playerGame.actualHp / playerGame.maxHp)) if playerGame.maxHp > 0 else 0
        hpColor = GREEN if hpRatio > 0.5 else ((255, 200, 0) if hpRatio > 0.25 else RED)
        hpBar = pygame.Rect(0, 0, 600, 36)
        hpBar.center = (centerX, 150)
        pygame.draw.rect(screen, GRAY, hpBar)
        pygame.draw.rect(screen, hpColor, (hpBar.x, hpBar.y, int(hpBar.width * hpRatio), hpBar.height))
        pygame.draw.rect(screen, WHITE, hpBar, 2)
        hpText = fonte.render(f"Vida: {playerGame.actualHp} / {playerGame.maxHp}", True, WHITE)
        screen.blit(hpText, hpText.get_rect(center=hpBar.center))
        xpRatio = max(0, min(1, playerGame.xpLevel / 100))
        xpBar = pygame.Rect(0, 0, 600, 14)
        xpBar.center = (centerX, 195)
        pygame.draw.rect(screen, GRAY, xpBar)
        pygame.draw.rect(screen, (80, 150, 255), (xpBar.x, xpBar.y, int(xpBar.width * xpRatio), xpBar.height))
        pygame.draw.rect(screen, WHITE, xpBar, 2)
        xpText = fonte.render(f"XP: {playerGame.xpLevel} / 100", True, WHITE)
        screen.blit(xpText, xpText.get_rect(center=(centerX, 222)))
        colW, rowH = 400, 44
        leftX, rightX = centerX - 450, centerX + 50
        equipped = playerGame.currentHabilties
        available = [(n, d) for n, d in playerGame.habilities.items() if n not in equipped]
        screen.blit(fonte.render("Desbloqueadas", True, WHITE), (leftX, 265))
        screen.blit(fonte.render(f"Equipadas ({len(equipped)}/{MAX_EQUIPPED})", True, WHITE), (rightX, 265))
        inventoryButtons = []
        area_visivel = pygame.Rect(leftX - 10, 305, colW + 20, currentResolution[1] - 420)
        max_scroll = max(0, (len(available) * rowH) - area_visivel.height)
        if inventoryScrollY < -max_scroll:
            inventoryScrollY = -max_scroll

        screen.set_clip(area_visivel)
        y = 305 + inventoryScrollY
        for habName, dmg in available:
            rect = pygame.Rect(leftX, y, colW, 40)
            if rect.colliderect(area_visivel):
                cor = GRAY
                if rect.collidepoint(rato):
                    cor = tuple(min(255, c + 50) for c in cor)
                pygame.draw.rect(screen, cor, rect, border_radius=6)
                pygame.draw.rect(screen, WHITE, rect, 2, border_radius=6)
                screen.blit(fonte.render(f"{habName} (Dano: {dmg})", True, WHITE), (leftX + 10, y + 8))
                inventoryButtons.append((rect, habName, False))
            y += rowH
        screen.set_clip(None)
        y = 305
        equipped_items = list(equipped.items())
        for habName, dmg in equipped_items:
            rect = pygame.Rect(rightX, y, colW, 40)
            cor = (0, 140, 0)
            if rect.collidepoint(rato):
                cor = tuple(min(255, c + 50) for c in cor)

            pygame.draw.rect(screen, cor, rect, border_radius=6)
            pygame.draw.rect(screen, WHITE, rect, 2, border_radius=6)
            screen.blit(fonte.render(f"{habName} (Dano: {dmg})", True, WHITE), (rightX + 10, y + 8))
            inventoryButtons.append((rect, habName, True))
            y += rowH

        for _ in range(MAX_EQUIPPED - len(equipped_items)):
            rect = pygame.Rect(rightX, y, colW, 40)
            pygame.draw.rect(screen, (120, 120, 120), rect, 2, border_radius=6)
            screen.blit(fonte.render("(vazio)", True, (150, 150, 150)), (rightX + 10, y + 8))
            y += rowH

        ajuda = fonte.render("Roda o scroll do rato para veres tudo. ESC para voltar.", True, WHITE)
        screen.blit(ajuda, ajuda.get_rect(center=(centerX, currentResolution[1] - 90)))
        if inventoryMsgTimer > 0 and inventoryMsg:
            msg = fonte.render(inventoryMsg, True, RED)
            screen.blit(msg, msg.get_rect(center=(centerX, currentResolution[1] - 125)))

        if inventoryMsgTimer > 0:
            inventoryMsgTimer -= 1

    # Renderização do estado de batalha
    elif gameState == "battle":
        screen.blit(battle_bg, (0, 0))
        colidedEnemies[0].update()
        enemyImage = colidedEnemies[0].image
        rectEnemy = enemyImage.get_rect(center=(currentResolution[0] - 400, centerY + 300))
        screen.blit(enemyImage, rectEnemy.topleft)
        imagem_jogador = playerGame.image
        rect_jogador = imagem_jogador.get_rect(center=(400, centerY + 300))
        screen.blit(imagem_jogador, rect_jogador.topleft)
        player_life = fonte.render(f"Vida: {playerGame.actualHp}", True, GREEN)
        enemy_life = fonte.render(f"{colidedEnemies[0].name}: {colidedEnemies[0].actualHp}", True, RED)
        screen.blit(player_life, (20, 20))
        screen.blit(enemy_life, (currentResolution[0] - 300, 20))
        text_title = fonte.render("Habilidades disponiveis:", True, WHITE)
        screen.blit(text_title, (20, 100))
        habilityButtons = []
        pos_y = 150
        for habilityName, damage in playerGame.currentHabilties.items():
            real_damage = multiplyDamage(damage, playerGame.attackMultiplier)
            backGroundColor = GREEN if currentHability == habilityName else GRAY
            rect_button = pygame.Rect(20, pos_y, 400, 40)
            pygame.draw.rect(screen, backGroundColor, rect_button)
            pygame.draw.rect(screen, WHITE, rect_button, 2)
            texto_hab = fonte.render(f"{habilityName} (Dano: {real_damage})", True, WHITE)
            screen.blit(texto_hab, (30, pos_y + 8))
            habilityButtons.append((rect_button, habilityName))
            pos_y += 50

        pos_y += 20
        rect_run = pygame.Rect(20, pos_y, 400, 40)
        cor_correr = (150, 0, 0) if rect_run.collidepoint(pygame.mouse.get_pos()) else RED
        pygame.draw.rect(screen, cor_correr, rect_run)
        pygame.draw.rect(screen, WHITE, rect_run, 2)
        texto_correr = fonte.render("Fugir da Batalha", True, WHITE)
        screen.blit(texto_correr, (30, pos_y + 8))
        if enemyTurn:
            victory = False
            if colidedEnemies[0].actualHp > 0:
                playerGame.actualHp -= colidedEnemies[0].damage
                if playerGame.actualHp < 0: playerGame.actualHp = 0
                canClick = False
                enemyAttackTiemr = 120

            else:
                gameState = "mapRoaming"
                habilityName = colidedEnemies[0].hability
                habilityDamage = colidedEnemies[0].damage
                enemyXp = colidedEnemies[0].xp
                healHp(playerGame, enemyXp)
                playerGame.xpLevel += enemyXp
                playerGame.habilities[habilityName] = habilityDamage
                if len(playerGame.currentHabilties) < MAX_EQUIPPED:
                    playerGame.currentHabilties[habilityName] = habilityDamage

                defeatedEnemies.add(colidedEnemies[0].name)
                victory = True
                colidedEnemies[0].kill()
                colidedEnemies.clear()

            enemyTurn = False
            playerTurn = True
            checkForLevelUp(playerGame)
            if victory:
                saveGameData(playerGame)

            if playerGame.actualHp <= 0:
                gameState = "Game Over"
                enemyAttackTiemr = 0
                canClick = True

    if enemyAttackTiemr > 0:
        attack_text = fonte.render(f"{colidedEnemies[0].name} usa {colidedEnemies[0].hability}!", True, RED)
        lifePoint_text = fonte.render(f"-{colidedEnemies[0].damage} HP", True, RED)
        atck_text_rect = attack_text.get_rect(center=(centerX, centerY))
        life_text_rect = lifePoint_text.get_rect(center=(centerX, centerY + 40))
        total_text = atck_text_rect.union(life_text_rect)
        bg_rect = total_text.inflate(40, 40)
        pygame.draw.rect(screen, BLACK, bg_rect)
        pygame.draw.rect(screen, WHITE, bg_rect, 2)
        screen.blit(attack_text, atck_text_rect.topleft)
        screen.blit(lifePoint_text, life_text_rect.topleft)
        enemyAttackTiemr -= 1
        if enemyAttackTiemr <= 0:
            canClick = True

    pygame.display.flip()
    clock.tick(60)

pygame.quit()