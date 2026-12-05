"""Blackjack rules, independent of Discord."""

import random


class BlackjackGame:
    """A single player against the dealer."""

    def __init__(self):
        self.deck = [(rank, suit) for suit in '♠♥♦♣' for rank in
                     ('A', '2', '3', '4', '5', '6', '7', '8', '9',
                      '10', 'J', 'Q', 'K')]
        random.SystemRandom().shuffle(self.deck)
        self.player = [self.deck.pop(), self.deck.pop()]
        self.dealer = [self.deck.pop(), self.deck.pop()]
        self.result = None
        if self.natural(self.player) or self.natural(self.dealer):
            self.stand()

    @staticmethod
    def score(hand):
        total = sum(11 if r == 'A' else 10 if r in 'JQK' else int(r)
                    for r, _ in hand)
        aces = sum(r == 'A' for r, _ in hand)
        while total > 21 and aces:
            total -= 10
            aces -= 1
        return total

    @classmethod
    def natural(cls, hand):
        return len(hand) == 2 and cls.score(hand) == 21

    def hit(self):
        if self.result is not None:
            return
        self.player.append(self.deck.pop())
        if self.score(self.player) > 21:
            self.result = 'loss'
        elif self.score(self.player) == 21:
            self.stand()

    def stand(self):
        if self.result is not None:
            return
        p, d = self.natural(self.player), self.natural(self.dealer)
        if p or d:
            self.result = 'push' if p and d else 'natural' if p else 'loss'
            return
        while self.score(self.dealer) < 17:
            self.dealer.append(self.deck.pop())
        p, d = self.score(self.player), self.score(self.dealer)
        self.result = ('loss' if p > 21 else 'win' if d > 21 or p > d
                       else 'push' if p == d else 'loss')

    @staticmethod
    def display(hand):
        return '  '.join(rank + suit for rank, suit in hand)
