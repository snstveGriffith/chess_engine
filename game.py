import os
from collections import Counter

import pygame

from board import Board
from search import best_move

SCREEN_SIZE = 1000
SQUARE = SCREEN_SIZE // 10   ## the board is 8 squares with a 1-square margin on each side
PIECE_SIZE = int(SQUARE * 0.8)
CPU_DEPTH = 3  ## 4 plays stronger but can take a few seconds per move
PIECE_NAMES = {1: 'pawn', 2: 'knight', 3: 'bishop', 4: 'rook', 5: 'queen', 6: 'king'}
IMAGE_DIR = os.path.dirname(os.path.abspath(__file__))

## Promotion popup: a white box in the middle of the screen with four choices
POPUP = pygame.Rect(SCREEN_SIZE // 4, SCREEN_SIZE * 3 // 8, SCREEN_SIZE // 2, SCREEN_SIZE // 4)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_SIZE, SCREEN_SIZE))
        pygame.display.set_caption("Like and Subscribe")
        self.font = pygame.font.SysFont(None, 36)
        self.clock = pygame.time.Clock()

        self.piece_images = {}
        for kind, name in PIECE_NAMES.items():
            for team, color in ((1, 'w'), (-1, 'b')):
                image = pygame.image.load(os.path.join(IMAGE_DIR, f'{color}_{name}_png_1024px.png'))
                self.piece_images[kind * team] = pygame.transform.smoothscale(image, (PIECE_SIZE, PIECE_SIZE))

        slot = POPUP.width // 4
        self.promotion_rects = {
            piece: pygame.Rect(POPUP.x + i * slot + (slot - PIECE_SIZE) // 2,
                               POPUP.centery - PIECE_SIZE // 2, PIECE_SIZE, PIECE_SIZE)
            for i, piece in enumerate((2, 3, 4, 5))  ## knight, bishop, rook, queen
        }

        self.board = Board()
        self.active_team = 1         ## the player is white, the CPU is black
        self.selected_square = None
        self.promotion_target = None  ## square a pawn is promoting on, while the popup is open
        self.result = None           ## 1 = white wins, -1 = black wins, 0 = draw
        self.positions = Counter([self.board.key()])

    def play(self, row, col, new_row, new_col, promotion_piece=None):
        self.board.move_piece(row, col, new_row, new_col, promotion_piece)
        self.active_team *= -1
        self.selected_square = None
        self.promotion_target = None

        key = self.board.key()
        self.positions[key] += 1
        self.result = self.board.check_for_win(self.active_team)
        if self.result is None and self.positions[key] >= 3:  ## threefold repetition
            self.result = 0

    def click(self, pos):
        if self.promotion_target:
            for piece, rect in self.promotion_rects.items():
                if rect.collidepoint(pos):
                    self.play(*self.selected_square, *self.promotion_target, piece)
                    return
            self.promotion_target = None  ## clicked outside the choices: cancel
            return

        col = (pos[0] - SQUARE) // SQUARE
        row = (pos[1] - SQUARE) // SQUARE
        if not (0 <= row < 8 and 0 <= col < 8):
            self.selected_square = None
            return

        if self.selected_square:
            moves = [m for m in self.board.get_legal_moves(*self.selected_square) if m[:2] == (row, col)]
            if len(moves) > 1:  ## several moves to one square = promotion, let the player choose
                self.promotion_target = (row, col)
                return
            if moves:
                self.play(*self.selected_square, *moves[0])
                return

        ## Select one of your own pieces, or clear the selection
        self.selected_square = (row, col) if self.board.state[row][col] * self.active_team > 0 else None

    def draw(self):
        self.screen.fill("#000000")
        checked_kings = [self.board.king_pos(t) for t in (1, -1) if self.board.in_check(t)]

        for row in range(8):
            for col in range(8):
                x = col * SQUARE + SQUARE
                y = row * SQUARE + SQUARE
                color = "#061F0B" if (row + col) % 2 else "#42AB52"
                pygame.draw.rect(self.screen, color, (x, y, SQUARE, SQUARE))

                if (row, col) in checked_kings:
                    pygame.draw.rect(self.screen, "red", (x, y, SQUARE, SQUARE), 4)
                if (row, col) == self.selected_square:
                    pygame.draw.rect(self.screen, "#D95A88", (x, y, SQUARE, SQUARE), 4)

                piece = self.board.state[row][col]
                if piece != 0:
                    self.screen.blit(self.piece_images[piece], (x + SQUARE * 0.1, y + SQUARE * 0.1))

        if self.promotion_target:
            pygame.draw.rect(self.screen, "white", POPUP)
            for piece, rect in self.promotion_rects.items():
                self.screen.blit(self.piece_images[piece], rect.topleft)

        if self.result is not None:
            text = {1: "White Wins", -1: "Black Wins", 0: "Draw"}[self.result]
            box = pygame.Rect(SCREEN_SIZE // 4, 15, SCREEN_SIZE // 2, 50)
            pygame.draw.rect(self.screen, "white", box)
            pygame.draw.rect(self.screen, "black", box, 2)
            text_surface = self.font.render(text, True, "black")
            self.screen.blit(text_surface, text_surface.get_rect(center=box.center))

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                      and self.active_team == 1 and self.result is None):
                    self.click(event.pos)

            self.draw()
            pygame.display.flip()

            if self.active_team == -1 and self.result is None:  ## CPU TAKES TURN
                self.play(*best_move(self.board, -1, CPU_DEPTH))
                pygame.event.clear(pygame.MOUSEBUTTONDOWN)  ## ignore clicks made while it was thinking

            self.clock.tick(60)
        pygame.quit()


if __name__ == "__main__":
    Game().run()
