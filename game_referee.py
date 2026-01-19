"""
Rock–Paper–Scissors-Bomb Game Referee Agent
"""

import random
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any


@dataclass
class GameState:
    round: int = 1
    max_rounds: int = 3
    user_score: int = 0
    bot_score: int = 0
    user_bomb_used: bool = False
    bot_bomb_used: bool = False
    history: List[Dict] = field(default_factory=list)
    game_over: bool = False


@dataclass
class AgentContext:
    state: GameState
    metadata: Dict[str, Any] = field(default_factory=dict)

TOOL_REGISTRY: Dict[str, Dict] = {}


def tool(name: str, input_schema: Dict, output_schema: Dict):
    def decorator(fn: Callable):
        TOOL_REGISTRY[name] = {
            "fn": fn,
            "input_schema": input_schema,
            "output_schema": output_schema,
        }
        return fn
    return decorator


VALID_MOVES = {"rock", "paper", "scissors", "bomb"}
MOVE_ALIASES = {
    'r': 'rock', 'rocks': 'rock',
    'p': 'paper', 'papher': 'paper', 'paher': 'paper', 'papper': 'paper', 'papers': 'paper',
    's': 'scissors', 'scissor': 'scissors', 'scisors': 'scissors',
    'b': 'bomb', 'bombs': 'bomb',
    '🪨': 'rock', '🗿': 'rock', '⛰️': 'rock',
    '📄': 'paper', '📃': 'paper', '🧻': 'paper',
    '✂️': 'scissors', '✂': 'scissors',
    '💣': 'bomb', '🧨': 'bomb', '💥': 'bomb'
}


@tool(
    name="validate_move",
    input_schema={
        "type": "object",
        "properties": {
            "move": {"type": "string"},
            "player": {"type": "string", "enum": ["user", "bot"]},
        },
        "required": ["move", "player"],
    },
    output_schema={
        "type": "object",
        "properties": {
            "valid": {"type": "boolean"},
            "move": {"type": "string"},
            "reason": {"type": "string"},
        },
    },
)
def validate_move(ctx: AgentContext, move: str, player: str) -> Dict:
    user_input = move.lower().strip()
    
    if user_input in VALID_MOVES:
        validated_move = user_input

    elif user_input in MOVE_ALIASES:
        validated_move = MOVE_ALIASES[user_input]
    else:
        found_move = None
        for alias, valid_move in MOVE_ALIASES.items():
            if alias in user_input:
                found_move = valid_move
                break
        
        if found_move:
            validated_move = found_move
        else:
            return {
                "valid": False, 
                "move": "", 
                "reason": f"Invalid move: '{move}'. Use: rock 🪨, paper 📄, scissors ✂️, or bomb 💣"
            }

    if validated_move == "bomb":
        if player == "user" and ctx.state.user_bomb_used:
            return {"valid": False, "move": validated_move, "reason": "User already used bomb."}
        if player == "bot" and ctx.state.bot_bomb_used:
            return {"valid": False, "move": validated_move, "reason": "Bot already used bomb."}

    return {"valid": True, "move": validated_move, "reason": "Valid move."}


@tool(
    name="resolve_round",
    input_schema={
        "type": "object",
        "properties": {
            "user_move": {"type": "string"},
            "bot_move": {"type": "string"},
        },
        "required": ["user_move", "bot_move"],
    },
    output_schema={
        "type": "object",
        "properties": {
            "winner": {"type": "string", "enum": ["user", "bot", "draw"]},
            "explanation": {"type": "string"},
        },
    },
)
def resolve_round(ctx: AgentContext, user_move: str, bot_move: str) -> Dict:
    if user_move == bot_move:
        return {"winner": "draw", "explanation": "Both chose the same move."}

    if user_move == "bomb":
        return {"winner": "user", "explanation": "Bomb beats everything."}
    if bot_move == "bomb":
        return {"winner": "bot", "explanation": "Bomb beats everything."}

    beats = {
        "rock": "scissors",
        "scissors": "paper",
        "paper": "rock",
    }

    if beats[user_move] == bot_move:
        return {"winner": "user", "explanation": f"{user_move} beats {bot_move}."}
    else:
        return {"winner": "bot", "explanation": f"{bot_move} beats {user_move}."}


@tool(
    name="update_game_state",
    input_schema={
        "type": "object",
        "properties": {
            "user_move": {"type": "string"},
            "bot_move": {"type": "string"},
            "winner": {"type": "string"},
            "user_move_valid": {"type": "boolean"},
        },
        "required": ["user_move", "bot_move", "winner", "user_move_valid"],
    },
    output_schema={"type": "null"},
)
def update_game_state(
    ctx: AgentContext,
    user_move: str,
    bot_move: str,
    winner: str,
    user_move_valid: bool,
) -> None:
    state = ctx.state

    if user_move == "bomb":
        state.user_bomb_used = True
    if bot_move == "bomb":
        state.bot_bomb_used = True

    if user_move_valid:
        if winner == "user":
            state.user_score += 1
        elif winner == "bot":
            state.bot_score += 1

    state.history.append(
        {
            "round": state.round,
            "user_move": user_move,
            "bot_move": bot_move,
            "winner": winner,
        }
    )

    state.round += 1
    if state.round > state.max_rounds:
        state.game_over = True

class RefereeAgent:
    def __init__(self):
        self.ctx = AgentContext(state=GameState())

    def explain_rules(self):
        print(
            "Rules:\n"
            "- Best of 3 rounds\n"
            "- Moves: rock, paper, scissors, bomb\n"
            "- Bomb usable once per player\n"
            "- Invalid input wastes the round\n"
        )

    def get_user_move(self) -> str:
        return input("Your move: ").strip().lower()

    def get_bot_move(self) -> str:
        options = ["rock", "paper", "scissors"]
        if not self.ctx.state.bot_bomb_used and random.random() < 0.25:
            options.append("bomb")
        return random.choice(options)

    def play_round(self):
        print(f"\n--- Round {self.ctx.state.round} ---")

        user_input = self.get_user_move()
        bot_move = self.get_bot_move()

        validation = validate_move(self.ctx, user_input, "user")

        if not validation["valid"]:
            print(f"Invalid move: {validation['reason']}")
            print(f"Bot played: {bot_move}")

            update_game_state(
                self.ctx,
                user_input,
                bot_move,
                winner="bot",
                user_move_valid=False,
            )
            return

        user_move = validation["move"]
        result = resolve_round(self.ctx, user_move, bot_move)

        update_game_state(
            self.ctx,
            user_move,
            bot_move,
            winner=result["winner"],
            user_move_valid=True,
        )

        print(f"You played: {user_move}")
        print(f"Bot played: {bot_move}")
        print(f"Result: {result['winner'].upper()} — {result['explanation']}")
        print(
            f"Score → You: {self.ctx.state.user_score} | "
            f"Bot: {self.ctx.state.bot_score}"
        )

    def conclude_game(self):
        print("\n=== Game Over ===")
        if self.ctx.state.user_score > self.ctx.state.bot_score:
            print("Final Result: USER WINS !")
        elif self.ctx.state.bot_score > self.ctx.state.user_score:
            print("Final Result: BOT WINS :(")
        else:
            print("Final Result: DRAW")

    def run(self):
        self.explain_rules()
        while not self.ctx.state.game_over:
            self.play_round()
        self.conclude_game()



if __name__ == "__main__":
    RefereeAgent().run()
