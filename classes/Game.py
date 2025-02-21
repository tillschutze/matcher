from classes.Board import MainBoard, Pattern
from classes.Deck import Deck
from classes.ActionButton import ActionButton
from classes.Cell import Cell, PlayerBoardCell
from typing import Dict, Optional, List
import pygame
import Constants

from classes.Player import Player


class Game:
    def __init__(self, screen, colors, dimension, player_count = 2):
        self.screen: pygame.Surface = screen
        self.board: MainBoard = MainBoard(dimension, colors)
        self.deck: Deck = Deck(colors)
        self.players: List[Player] = [Player(self.deck) for _ in range(player_count)]
        self.active_index = 0
        self.endTurnButton: ActionButton = ActionButton((50, 290, Constants.BUTTON_WIDTH, Constants.BUTTON_HEIGHT), "End Turn", self.end_turn)
        self.swapButton: ActionButton = ActionButton((Constants.ACTION_BUTTON_ORIGIN_X, 50, Constants.BUTTON_WIDTH, Constants.BUTTON_HEIGHT), "Swap Stones", self.start_swapping_stones)
        self.revealButton: ActionButton = ActionButton((Constants.ACTION_BUTTON_ORIGIN_X, 130, Constants.BUTTON_WIDTH, Constants.BUTTON_HEIGHT), "Reveal", self.start_reveal)
        self.resolveButton: ActionButton = ActionButton((Constants.ACTION_BUTTON_ORIGIN_X, 210, Constants.BUTTON_WIDTH, Constants.BUTTON_HEIGHT), "Resolve", self.start_resolving_card)
        self.cardSwapButton: ActionButton = ActionButton((Constants.ACTION_BUTTON_ORIGIN_X, 290, Constants.BUTTON_WIDTH, Constants.BUTTON_HEIGHT), "Swap Cards", self.start_swapping_card)
        self.is_swapping_stones: bool = False
        self.is_swapping_cards: bool = False
        self.is_revealing: bool = False
        self.is_resolving_card: bool = False
        self.stone_swap_state: Optional[Dict] = None
        self.card_swap_state: Optional[Dict] = None

    @property
    def active_player(self):
        return self.players[self.active_index]

    def end_turn(self):
        self.active_index = (self.active_index + 1) % len(self.players)
        self.active_player.is_initial_action = True

    def draw(self, screen):
        self.board.draw_board(screen)
        self.active_player.player_board.draw_board(screen)
        self.swapButton.draw(screen)
        self.revealButton.draw(screen)
        self.resolveButton.draw(screen)
        self.cardSwapButton.draw(screen)
        self.endTurnButton.draw(screen)
        
    def start_swapping_stones(self):
        self.is_swapping_stones = True
        self.stone_swap_state = None
        
    def handle_swapping_stones(self, clicked_cell: Cell):
        if self.stone_swap_state is None:
            self.stone_swap_state = {"source": clicked_cell, "adjacent": []}
            for cell in self.board.cells:
                if cell == clicked_cell:
                    continue
                if (cell.row == clicked_cell.row and abs(cell.col - clicked_cell.col) == 1) or (cell.col == clicked_cell.col and abs(cell.row - clicked_cell.row) == 1):
                    self.stone_swap_state["adjacent"].append(cell)
                    self.board.toggle_highlight(cell, True)
        
        else:
            if clicked_cell == self.stone_swap_state["source"]:
                for cell in self.stone_swap_state["adjacent"]:
                    self.board.toggle_highlight(cell, False)
                self.stone_swap_state = None
                return
            if clicked_cell in self.stone_swap_state["adjacent"]:
                source = self.stone_swap_state["source"]
                target = clicked_cell
                source.color, target.color = target.color, source.color
                for cell in self.stone_swap_state["adjacent"]:
                    self.board.toggle_highlight(cell, False)
                self.board.generate_pattern_list()
                self.is_swapping_stones = False
                self.stone_swap_state = None
                self.active_player.is_initial_action = False

    def start_swapping_card(self):
        self.is_swapping_cards = True
        self.card_swap_state = None

    def handle_swapping_cards(self, clicked_cell: PlayerBoardCell):
        if self.card_swap_state is None:
            self.card_swap_state = {"source": clicked_cell, "adjacent": []}
            row = clicked_cell.row
            for cell in self.active_player.player_board.board[row]:
                if cell == clicked_cell:
                    continue
                if cell.card and cell.card.isFaceUp:
                    self.card_swap_state["adjacent"].append(cell)
                    cell.card.highlight = True
        else:
            if clicked_cell == self.card_swap_state["source"]:
                for cell in self.card_swap_state["adjacent"]:
                    cell.card.highlight = False
                self.card_swap_state = None
                return
            if clicked_cell in self.card_swap_state["adjacent"]:
                source = self.card_swap_state["source"]
                target = clicked_cell
                source.card, target.card = target.card, source.card
                for cell in self.card_swap_state["adjacent"]:
                    cell.card.highlight = False
                source.card.highlight = False
                self.board.generate_pattern_list()
                self.is_swapping_cards = False
                self.card_swap_state = None
                self.active_player.is_initial_action = False

    def start_reveal(self):
        self.is_revealing = True

    def handle_reveal(self, clicked_cell: PlayerBoardCell):
        if not clicked_cell.card or clicked_cell.card.isFaceUp:
            return
        for cell in self.active_player.player_board.cells:
            if cell.row == clicked_cell.row and cell.col == clicked_cell.col -1 and (not cell.card or cell.card.isFaceUp):
                clicked_cell.card.flip()
                self.is_revealing = False
                self.active_player.is_initial_action = False
            else: continue

    def start_resolving_card(self):
        self.is_resolving_card = True

    def handle_resolving_card(self, clicked_cell: PlayerBoardCell):
        if clicked_cell.card.isFaceUp and clicked_cell.card.highlight:
            self.is_resolving_card = False
            self.active_player.is_initial_action = False
            action = clicked_cell.action
            clicked_cell.card = None

            print(action)
            if action == 'swap cards': self.is_swapping_cards = True
            elif action == 'swap stones': self.is_swapping_stones = True
            elif action == 'reveal': self.is_revealing = True
            elif action == 'resolve': self.is_resolving_card = True


    def find_matching_patterns(self):
        cells: List[PlayerBoardCell] = self.active_player.player_board.cells
        self.active_player.has_matching_pattern = False
        for cell in cells:
            if not cell.card or not cell.card.isFaceUp:
                continue

            if cell.col > 0 and  self.active_player.player_board.board[cell.row][cell.col -1].card:
                continue

            pattern = cell.card.pattern
            rotations: List[Pattern] = [
                pattern,
                [[pattern[1][0], pattern[0][0]], [pattern[1][1], pattern[0][1]]],
                [[pattern[1][1], pattern[1][0]], [pattern[0][1], pattern[0][0]]],
                [[pattern[0][1], pattern[1][1]], [pattern[0][0], pattern[1][0]]],
            ]

            for rotation in rotations:
                if rotation in self.board.patterns:
                    self.active_player.has_matching_pattern = True
                    cell.card.highlight = True
