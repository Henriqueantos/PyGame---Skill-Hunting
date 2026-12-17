import pygame

#--- Classe mãe ---
class enemy(pygame.sprite.Sprite):

    # Construtor da classe inimigo
    def __init__(self, x, y, name, life, damage, hability, xp, spriteSheet, frameWidth, frameHeight, columns,numFrames, proportions):
        super().__init__()

        # Atributos do inimigo
        self.name = name
        self.maxHp = life
        self.actualHp = life
        self.damage = damage
        self.hability = hability
        self.xp = xp
        self.frames = []
        red = (255, 0, 0)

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

        except:
            fallback_image = pygame.Surface((proportions[0], proportions[1]))
            fallback_image.fill(red)
            for i in range(numFrames):
                self.frames.append(fallback_image)

        self.currentFrame = 0
        self.image = self.frames[self.currentFrame]
        self.animationTimer = pygame.time.get_ticks()
        self.animationSpeed = 150
        self.rect = self.image.get_rect()
        self.worldPos = [x, y]
        self.rect.center = self.worldPos

    # Função de atualizar a animação do inimigo
    def update(self):
        agora = pygame.time.get_ticks()
        if agora - self.animationTimer > self.animationSpeed:
            self.animationTimer = agora
            self.currentFrame += 1
            if self.currentFrame >= len(self.frames):
                self.currentFrame = 0

            self.image = self.frames[self.currentFrame]


    # Função para o inimigo receber dano
    def recieveDamage(self, quantity):
        self.actualHp -= quantity
        if self.actualHp <= 0:
            self.die()

    # Função para o inimigo morrer
    def die(self):
        self.kill()


#--- Classes filhas (inimigos específicos) ---
class Boar(enemy):
    def __init__(self, x, y):
        super().__init__(
            x=x,
            y=y,
            name="Javali",
            life=45,
            damage=10,
            hability="Investida",
            xp = 60,
            spriteSheet="assets/sprites/Boar_Idle.png",
            frameWidth=32,
            frameHeight=32,
            numFrames= 4,
            columns = 4,
            proportions=[96, 96]
        )

class Fox(enemy):
    def __init__(self, x, y):
        super().__init__(
            x=x,
            y=y,
            name="Raposa",
            life=35,
            damage=8,
            hability="Ataque rápido",
            xp = 40,
            spriteSheet="assets/sprites/Fox_Idle.png",
            frameWidth=32,
            frameHeight=32,
            numFrames= 4,
            columns = 4,
            proportions=[96, 96]
        )

class GiantFox(enemy):
    def __init__(self, x, y):
        super().__init__(
            x=x,
            y=y,
            name="Raposa Gigante",
            life=100,
            damage=15,
            hability="Ataque rápido forte",
            xp = 60,
            spriteSheet="assets/sprites/Fox_Idle.png",
            frameWidth=32,
            frameHeight=32,
            numFrames= 4,
            columns = 4,
            proportions=[200, 200]
        )

class GiantBoar(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name = "Javali Gigante",
            life = 120,
            damage = 18,
            hability = "Investida + FORTE",
            xp = 45,
            spriteSheet = "assets/sprites/Boar_Idle.png",
            frameWidth = 32,
            frameHeight = 32,
            numFrames = 4,
            columns = 4,
            proportions= [200, 200]
        )

class Teostra(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Teostra",
            life=1000,
            damage=70,
            hability="Explosão de Fogo",
            xp = 200,
            spriteSheet="assets/sprites/Teostra_Idle.png",
            frameWidth=512,
            frameHeight=384,
            numFrames=14,
            columns = 5,
            proportions=[660, 600]
        )

class Mahoraga(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Mahoraga",
            life=50000,
            damage=85,
            hability="Espada divergente de 8 cabos",
            xp = 300,
            spriteSheet="assets/sprites/Mahoraga_Idle.png",
            frameWidth=1030,
            frameHeight=1190,
            numFrames=8,
            columns = 5,
            proportions=[268, 312]
        )

class Saiyajin(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Saiyajin",
            life=700,
            damage=500,
            hability="Kamehameha",
            xp = 350,
            spriteSheet="assets/sprites/Saiyajin_Idle.png",
            frameWidth=200,
            frameHeight=300,
            numFrames=4,
            columns = 4,
            proportions=[88, 132]
        )

class Pikachu(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Pikachu",
            life=50,
            damage=25,
            hability="Choque do Trovão",
            xp = 50,
            spriteSheet="assets/sprites/Pikachu_Idle.png",
            frameWidth=500,
            frameHeight=488,
            numFrames= 4,
            columns = 17,
            proportions=[62, 72]
        )

class Kuriboh(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Kuriboh",
            life=30,
            damage=5,
            hability="Pancada",
            xp = 15,
            spriteSheet="assets/sprites/Kuriboh_Idle.png",
            frameWidth=150,
            frameHeight=150,
            numFrames= 2,
            columns = 2,
            proportions=[64, 64]
        )

class IceKuriboh(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Kuriboh de Gelo",
            life=30,
            damage=5,
            hability="Pancada de gelo",
            xp = 15,
            spriteSheet="assets/sprites/KuribohIce_Idle.png",
            frameWidth=150,
            frameHeight=150,
            numFrames= 2,
            columns = 2,
            proportions=[64, 64]
        )

class KuribohGiant(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Kuriboh Gigante",
            life=100,
            damage=15,
            hability="Pancada gigante",
            xp = 30,
            spriteSheet="assets/sprites/Kuriboh_Idle.png",
            frameWidth=150,
            frameHeight=150,
            numFrames= 2,
            columns = 2,
            proportions=[96, 96]
        )

class IceKuribohGiant(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Kuriboh de Gelo Gigante",
            life=100,
            damage=15,
            hability="Pancada gigante de gelo",
            xp = 30,
            spriteSheet="assets/sprites/KuribohIce_Idle.png",
            frameWidth=150,
            frameHeight=150,
            numFrames= 2,
            columns = 2,
            proportions=[96, 96]
        )

class VastoLorde(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Vasto Lorde",
            life=2200,
            damage=110,
            hability="Bankai",
            xp = 400,
            spriteSheet="assets/sprites/VastoLorde_Idle.png",
            frameWidth=500,
            frameHeight=488,
            numFrames= 4,
            columns = 4,
            proportions=[170, 170]
        )

class Godzilla(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Godzilla",
            life=40000,
            damage=400,
            hability="Sopro atómico",
            xp = 1000,
            spriteSheet="assets/sprites/Godzilla_Idle.png",
            frameWidth=1024,
            frameHeight=576,
            numFrames= 49,
            columns = 5,
            proportions=[360, 360]
        )

class BlackBeard(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Black Beard",
            life=300,
            damage=888,
            hability="Buraco Negro",
            xp = 900,
            spriteSheet="assets/sprites/BlackBeard_Idle.png",
            frameWidth=1920,
            frameHeight=1500,
            numFrames= 16,
            columns = 5,
            proportions=[300, 300]
        )

class Dinossauro(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Dinosauro",
            life=220,
            damage=35,
            hability="Mordida",
            xp = 75,
            spriteSheet="assets/sprites/Dinossaur_Idle.png",
            frameWidth=440,
            frameHeight=440,
            numFrames= 16,
            columns = 5,
            proportions=[216, 216]
        )

class Luffy(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Luffy",
            life=750,
            damage=100,
            hability="Gomu Gomu no Pistol",
            xp = 180,
            spriteSheet="assets/sprites/Luffy_Idle.png",
            frameWidth=526,
            frameHeight=548,
            numFrames= 4,
            columns = 4,
            proportions=[188, 188]
        )

class SpringTrap(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Spring Trap",
            life=150,
            damage=30,
            hability="Jump Attack",
            xp = 60,
            spriteSheet="assets/sprites/SpringTrap_Idle.png",
            frameWidth=140,
            frameHeight=200,
            numFrames= 50,
            columns = 5,
            proportions=[128, 168]
        )

class DarkMagician(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Dark Magician",
            life=450,
            damage=55,
            hability="Ataque da Magia Negra",
            xp = 120,
            spriteSheet="assets/sprites/DarkMagician_Idle.png",
            frameWidth=256,
            frameHeight=256,
            numFrames= 30,
            columns = 5,
            proportions=[180, 180]
        )

class OrphanKos(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Orphan Of Kos",
            life=350,
            damage=45,
            hability="Embrião do KOS",
            xp = 150,
            spriteSheet="assets/sprites/OrphanKos_Idle.png",
            frameWidth=268,
            frameHeight=268,
            numFrames= 22,
            columns = 5,
            proportions=[160, 160]
        )

class ZoroXSanji(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Zoro X Sanji",
            life=1,
            damage=1,
            hability="NADA",
            xp = 1,
            spriteSheet="assets/sprites/ZoroVsSanji.png",
            frameWidth=150,
            frameHeight=150,
            numFrames= 59,
            columns = 5,
            proportions=[256, 256]
        )

class Werewolf(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Werewolf",
            life=280,
            damage=40,
            hability="Garras malditas",
            xp = 85,
            spriteSheet="assets/sprites/Werewolf_Idle.png",
            frameWidth=512,
            frameHeight=345,
            numFrames= 24,
            columns = 5,
            proportions=[248, 208]
        )

class Yuji(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Yuji",
            life=400,
            damage=50,
            hability="Energia amaldiçoada",
            xp = 110,
            spriteSheet="assets/sprites/Yuji_Idle.png",
            frameWidth=356,
            frameHeight=344,
            numFrames= 48,
            columns = 5,
            proportions=[184, 184]
        )

class Gojo(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Gojo",
            life=1200,
            damage=350,
            hability="Infinito",
            xp = 300,
            spriteSheet="assets/sprites/Gojo_Idle.png",
            frameWidth=171,
            frameHeight=172,
            numFrames= 8,
            columns = 5,
            proportions=[170, 170]
        )

class Guts(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Guts",
            life=600,
            damage=55,
            hability="Ataque da Dragon Slayer",
            xp = 140,
            spriteSheet="assets/sprites/Guts_Idle.png",
            frameWidth=1080,
            frameHeight=1080,
            numFrames= 50,
            columns = 5,
            proportions=[370, 370]
        )

class Naruto(enemy):
    def __init__(self, x, y):
        super().__init__(
            x = x,
            y = y,
            name="Naruto",
            life=660,
            damage=70,
            hability="Rasengan",
            xp = 200,
            spriteSheet="assets/sprites/Naruto_Idle.png",
            frameWidth=550,
            frameHeight=590,
            numFrames= 23,
            columns = 5,
            proportions=[160, 160]
        )