import random
import time

class Card:
    def __init__(self, color, number):
        self.color = color
        self.number = number

class Deck:
    def __init__(self):
        self.cards = []
        colors = ['red', 'green', 'blue', 'yellow']
        numbers = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'reverse', 'reverse', 'draw2', 'draw2', 'skip', 'skip']

        for _ in range(4):
            for color in colors:
                for number in numbers:
                    self.cards.append(Card(color, number))
            
            for _ in range(4):
                self.cards.append(Card('wild', '4'))
                self.cards.append(Card('wild', '0'))

    def shuffle(self, cards_to_add=None):
        if cards_to_add:
            self.cards.extend(cards_to_add)
        random.shuffle(self.cards)

    def draw(self, times, discard_pile=None):
        drawn_cards = []
        if len(self.cards) < times:
            self.shuffle(discard_pile)
            temp_number = discard_pile[-1]
            discard_pile.clear()
            discard_pile.append(temp_number)
        for _ in range(times):
            drawn_cards.append(self.cards.pop())
        return drawn_cards

class Game:
    def __init__(self, players, deck):
        self.players = players
        self.deck = deck
        self.discard_pile = []
        self.turn = -1
        self.reverse = False

    def start(self):
        self.deck.shuffle()
        for player in self.players:
            player.hand.extend(self.deck.draw(7))

        self.discard_pile.extend(self.deck.draw(1))

    def find_next_player(self, pos):
        if not self.reverse:
            return (pos + 1) % len(self.players)
        else:
            return (pos - 1) % len(self.players)

    def play(self):
        while True:
            for i, player in enumerate(self.players):
                if len(player.hand) == 0:
                    global wins
                    if player.difficulty == 'hard':
                        wins += 1
                    return i + 1

            self.turn = self.find_next_player(self.turn)

            self.discard_pile.append(self.players[self.turn].play(self.discard_pile[-1], self.deck, self.discard_pile, self.players[self.find_next_player(self.turn)]))
            print(f"Player {self.turn + 1} played a {self.discard_pile[-1].color} {self.discard_pile[-1].number}")

            for player in self.players:
                if not isinstance(player, Player):
                    player.remembered_cards.append(self.discard_pile[-1])

            if self.discard_pile[-1].number == 'reverse':
                self.reverse = not self.reverse
            if self.discard_pile[-1].number == 'draw2':
                self.players[self.find_next_player(self.turn)].hand.extend(self.deck.draw(2, self.discard_pile))
                self.turn = self.find_next_player(self.turn)
            if self.discard_pile[-1].number == 'skip':
                self.turn = self.find_next_player(self.turn)
            if self.discard_pile[-1].color == 'wild':
                self.discard_pile[-1].color = self.players[self.turn].choose_color()
                print(f"Chosen color: {self.discard_pile[-1].color}")
                if self.discard_pile[-1].number == '4':
                    self.players[self.find_next_player(self.turn)].hand.extend(self.deck.draw(4, self.discard_pile))
                    self.turn = self.find_next_player(self.turn)
                    print(f"Player {self.turn + 1} drew 4 cards")
                    self.turn = self.find_next_player(self.turn)
            time.sleep(1)

class Bot:
    def __init__(self, difficulty):
        self.hand = []
        self.remembered_cards = []
        self.difficulty = difficulty

    def play(self, last_played_card, deck, discard_pile, next_player):
        if len(self.remembered_cards) > 280:
            self.remembered_cards = []
        playable_cards = []
        for card in self.hand:
            if card.number == last_played_card.number or card.color == last_played_card.color or card.color == 'wild':
                playable_cards.append(card)
        if playable_cards:
            if self.difficulty == 'easy':
                chosen_card = random.choice(playable_cards)
                self.hand.remove(chosen_card)
                return chosen_card
            best_card = self.find_best_card(playable_cards, next_player)
            self.hand.remove(best_card)
            return best_card
        else:
            while True:
                self.hand.extend(deck.draw(1, discard_pile))
                if self.hand[-1].number == last_played_card.number or self.hand[-1].color == last_played_card.color or self.hand[-1].color == 'wild':
                    return self.hand.pop()
        
    def choose_color(self):
        colors = ['red', 'green', 'blue', 'yellow']
        if self.difficulty == 'easy':
            return random.choice(colors)
        color_counts = {color: 0 for color in colors}

        for card in self.hand:
            if card.color in colors:
                color_counts[card.color] += 1

        max_value = max(color_counts.values())
        most_colors = [color for color, val in color_counts.items() if val == max_value]
        return random.choice(most_colors)
    
    def find_best_card(self, playable_cards, next_player):
        temp_playable_cards = playable_cards.copy()
        if len(next_player.hand) == 1:
            for card in temp_playable_cards:
                if card.color == 'wild' and card.number == 4:
                    return card
            for card in temp_playable_cards:
                if card.number == 'draw2':
                    return card
                
        temp_playable_cards = [card for card in temp_playable_cards if not (card.number in ('draw2', 'reverse', 'skip') or card.color == 'wild')]

        if temp_playable_cards:
            colors = {
                'red': 0,
                'blue': 0,
                'green': 0,
                'yellow': 0
            }
            for card in temp_playable_cards:
                colors[card.color] += 1
            useable_colors = { color: val for color, val in colors.items() if val != 0 }
            min_value = min(useable_colors.values())
            use_these_colors = [color for color, val in useable_colors.items() if val == min_value]
            temp_playable_cards = [card for card in temp_playable_cards if card.color in use_these_colors]
            for card in temp_playable_cards:
                if card in self.remembered_cards:
                    return card
            return random.choice(temp_playable_cards)
        
        temp_playable_cards = playable_cards.copy()
        for card in temp_playable_cards:
            if card.number == 'reverse':
                return card
        for card in temp_playable_cards:
            if card.number == 'skip':
                return card
        for card in temp_playable_cards:
            if card.number == 'draw2':
                return card
        for card in temp_playable_cards:
            if card.color == 'wild' and card.number == '0':
                return card
        else:
            return random.choice(temp_playable_cards)
            
class Player:
    def __init__(self):
        self.hand = []

    def play(self, last_played_card, deck, discard_pile, next_player):
        playable_cards = []
        for card in self.hand:
            if card.number == last_played_card.number or card.color == last_played_card.color or card.color == 'wild':
                playable_cards.append(card)
        if playable_cards:
            print("Your hand:")
            for idx, card in enumerate(self.hand):
                print(f"{idx + 1}: {card.color} {card.number}")
            
            while True:
                choice = input("Choose a card index to play, or 'd' to draw: ").strip().lower()
                valid_choices = ["d"] + [str(i+1) for i in range(len(self.hand))]
                if choice not in valid_choices:
                    print("Invalid choice")
                elif choice == 'd':
                    while True:
                        self.hand.extend(deck.draw(1, discard_pile))
                        print(f"Drew a {self.hand[-1].color} {self.hand[-1].number}")
                        if self.hand[-1].number == last_played_card.number or self.hand[-1].color == last_played_card.color or self.hand[-1].color == 'wild':
                            print("Playing card...")
                            return self.hand.pop()
                else:
                    if self.hand[int(choice) - 1] not in playable_cards:
                        print("Cannot play card. Wrong number and color!")
                    else:
                        temp_card = self.hand[int(choice) - 1]
                        self.hand.remove(temp_card)
                        return temp_card
        else:
            print("No playable cards. Drawing...")
            while True:
                self.hand.extend(deck.draw(1, discard_pile))
                print(f"Drew a {self.hand[-1].color} {self.hand[-1].number}. Playing it...")
                if self.hand[-1].number == last_played_card.number or self.hand[-1].color == last_played_card.color or self.hand[-1].color == 'wild':
                    print("Playing card...")
                    return self.hand.pop()

    def choose_color(self):
        while True:
            choice = input("Choose a color: ").strip().lower()
            if choice not in ["red", "yellow", "green", "blue"]:
                print("Invalid color")
            else:
                return choice

deck = Deck()
deck.shuffle()

players = [Bot('easy'), Bot('hard'), Bot('hard'), Player()]
random.shuffle(players)

game = Game(players, deck)
game.start()
game.play()