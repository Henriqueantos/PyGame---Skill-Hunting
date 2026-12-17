# Skill Hunting

Um jogo de aventura e batalha em duas dimensões (2D) desenvolvido em Python utilizando a biblioteca Pygame. No **Skill Hunting**, o jogador explora uma ilha detalhada com vários pontos de interesse e enfrenta uma grande variedade de inimigos inspirados em diferentes universos da cultura popular.

## Funcionalidades Principais
* **Exploração de Mapa em Ilha:** Cenário construído por mosaicos (tiles) com relva, areia, água animada, árvores, arbustos, pedras e cogumelos.
* **Pontos de Interesse:** Estruturas espalhadas pelo mapa, incluindo um castelo, farol, casa, igreja, vulcão e barco.
* **Sistema de Combate:** Ecrã de batalha dedicado (`battleBackground.png`) com uma vasta coleção de inimigos e chefes.
* **Menu Principal:** Interface inicial com fundo próprio (`menuBackground.png`).
* **Código Modular:** Estrutura organizada em ficheiros separados para a lógica principal (`main.py`), jogador (`player.py`), inimigos (`enemy.py`) e gestão do mapa (`gameMap.py` e `mapIsland.py`).

## Estrutura do Projeto
* `main.py`: Ponto de entrada do jogo e ciclo principal (game loop).
* `player.py`: Lógica, movimento e atributos do jogador.
* `enemy.py`: Definições e comportamentos dos inimigos.
* `gameMap.py` e `mapIsland.py`: Geração e renderização do mapa e da ilha.
* `assets/`: Contém todas as imagens (sprites) das personagens e elementos do cenário.

## Tecnologias Utilizadas
* **Python 3.12**
* **Pygame**

## Como Executar o Projeto
1. Certifica-te de que tens o Python instalado no teu computador.
2. Instala a biblioteca Pygame através do terminal:
   ```bash
   pip install pygame
