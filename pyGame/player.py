import pygame

class Player(pygame.sprite.Sprite):
    # Construtor da classe Player
    def __init__(self, x, y, life, damage, xpLevel):
        super().__init__()

        # Atributos do jogador
        self.maxHp = life
        self.actualHp = life
        self.attackDamage = damage
        self.attackMultiplier = 1.0
        self.xpLevel = xpLevel

        # Habilidades (Dicionários)
        self.habilities = {"Soco": 10}
        self.currentHabilties = {"Soco": 10}

        # Animação do jogador
        self.frames = []
        spriteSheet = "assets/sprites/Player_Idle.png"
        frameWidth = 384
        frameHeight = 256
        columns = 4
        numFrames = 16
        proportions = [210, 138]

        # Carregar a sprite sheet e criar os frames de animação
        try:
            originalSheet = pygame.image.load(spriteSheet).convert_alpha()
            for i in range(numFrames):
                col = i % columns
                row = i // columns
                x_pos = col * frameWidth
                y_pos = row * frameHeight
                frame_rect = pygame.Rect(x_pos, y_pos, frameWidth, frameHeight)
                frame_image = originalSheet.subsurface(frame_rect)
                frame_image = pygame.transform.scale(frame_image, (proportions[0], proportions[1]))
                self.frames.append(frame_image)

        except Exception as e:
            fallback_image = pygame.Surface((proportions[0], proportions[1]))
            fallback_image.fill((255, 255, 255))
            for i in range(numFrames):
                self.frames.append(fallback_image)

        self.currentFrame = 0
        self.image = self.frames[self.currentFrame]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.animationTimer = pygame.time.get_ticks()
        self.animationSpeed = 150

    # Função de atualizar a animação do jogador
    def update(self):
        now = pygame.time.get_ticks()
        if now - self.animationTimer > self.animationSpeed:
            self.animationTimer = now
            self.currentFrame += 1
            if self.currentFrame >= len(self.frames):
                self.currentFrame = 0

            self.image = self.frames[self.currentFrame]