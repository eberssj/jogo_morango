# 🍓 Jogo Morango

**Jogo de plataforma 2D em Python usando Pygame e Pygame Zero**.  
Controle o herói, evite inimigos, colete moedas e alcance a casa para vencer!

---

## 📂 Estrutura do Projeto

- `images/` → Imagens do jogo (herói, inimigos, moedas, plataformas, fundo, etc)
- `sounds/` → Músicas e efeitos sonoros
- `main.py` → Código principal do jogo
- `.gitignore` 
- `README.md` 

---

## 🐍 Requisitos

- Python 3.8 ou superior
- [Pygame](https://www.pygame.org/news)
- [Pygame Zero](https://pygame-zero.readthedocs.io/en/stable/)

---

## ⚡ Instalação e Configuração

1. **Clone o repositório:**

```bash
git clone https://github.com/eberssj/jogo_morango.git
cd jogo_morango
```
2. Crie um ambiente virtual:

```bash
python -m venv venv
```
3. Ative o ambiente virtual:

- Windows (PowerShell):
```bash
venv\Scripts\activate
```
- Linux / macOS:
```bash
source venv/bin/activate
```
4. Instale as dependências:

```bash
pip install pygame pgzero
```

## ▶️ Como Rodar o Jogo

- Com o ambiente virtual ativado, execute:

```bash
pgzrun main.py
```

---
 
## ⌨️ Controles

- A  → Andar para a esquerda

- D  → Andar para a direita

- W  → Pular

- Mouse → Navegar pelo menu e ativar/desativar som

## 📝 Observações

- O jogo possui sistema de pontuação, vidas e inimigos com animação de ataque.

- Ao alcançar a casa no final do nível, o jogador vence.
