# AI Game Referee - Rock-Paper-Scissors-Bomb
## Google ADK Agent Architecture Implementation

A conversational AI game referee demonstrating **Google ADK patterns** with explicit tools and clean state management.

## Quick Start

**CLI Mode:**
```bash
python game_referee.py
```

**Web UI Mode:**
```bash
python server.py
```

No external dependencies required!

## Google ADK Architecture

This implementation mirrors Google ADK internal patterns using:

- **AgentContext abstraction** for shared state
- **Explicit tool registration** with JSON schemas  
- **Deterministic state mutation** via tools only

The design is directly portable to Vertex AI Agent Builder.

### Tool Registry Pattern

```python
TOOL_REGISTRY: Dict[str, Dict] = {}

@tool(name="validate_move", input_schema={...}, output_schema={...})
def validate_move(ctx: AgentContext, move: str, player: str) -> Dict:
```

### Agent Context Pattern

```python
@dataclass
class AgentContext:
    state: GameState
    metadata: Dict[str, Any] = field(default_factory=dict)
```

## Game Rules

- **Best of 3 rounds**: Rock beats scissors, scissors beats paper, paper beats rock
- **Special move**: BOMB beats all other moves (once per player per game)  
- **Bomb vs bomb** = draw
- **Invalid input** wastes your round

## Architecture Overview

### Tool-Based State Management

The solution uses **4 explicit tools** with JSON schemas:

1. **`validate_move`** - Input validation and fuzzy matching
2. **`resolve_round`** - Game logic processing  
3. **`update_game_state`** - State mutation
4. **Game history tracking** - Persistent round history

### State Model

```python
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
```

**Key Design**: State lives in Python objects, not prompts, ensuring reliable persistence.

## Input Handling

### Typo Support
- `papher` → `paper`
- `scisors` → `scissors` 
- `r` → `rock`

### Emoji Support
- `🪨` → `rock`
- `📄` → `paper`
- `✂️` → `scissors`
- `💣` → `bomb`

## Agent Pipeline

```
User Input → validate_move → resolve_round → update_game_state → Response
     ↓           ↓              ↓               ↓                ↓
  "paper"   → Validate      → Process       → Update         → "You win!"
            input/typos     game logic     persistent       natural
                                          state            response
```

## Output Format

```
--- Round 1 ---
Your move: paper
You played: paper
Bot played: rock
Result: USER — paper beats rock.
Score → You: 1 | Bot: 0

--- Round 2 ---
Your move: bomb
You played: bomb
Bot played: scissors  
Result: USER — Bomb beats everything.
Score → You: 2 | Bot: 0

--- Round 3 ---
Your move: bomb
Invalid move: User already used bomb.
Bot played: paper

=== Game Over ===
Final Result: USER WINS !
```

## Technical Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  validate_move  │───▶│  resolve_round   │───▶│update_game_state│
│                 │    │                  │    │                 │
│ • Input parsing │    │ • Game rules     │    │ • Score updates │
│ • Typo handling │    │ • Winner logic   │    │ • Bomb tracking │
│ • Emoji support │    │ • Bomb logic     │    │ • Round advance │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ JSON Schema     │    │ JSON Schema      │    │ JSON Schema     │
│ Validation      │    │ Validation       │    │ Validation      │
└─────────────────┘    └──────────────────┘    └─────────────────┘

                    AgentContext State Management
                 ┌─────────────────────────────────┐
                 │  Persistent GameState Object    │
                 │  • Round tracking               │
                 │  • Score management             │
                 │  • Bomb usage flags             │
                 │  • Complete game history        │
                 └─────────────────────────────────┘
```

The solution demonstrates **proper Google ADK patterns** with tool-based architecture, explicit state management, and production-ready JSON schema validation.

## Interactive Web UI

The interactive web UI is available separately in `game.html` with `server.py` for those who want a visual interface:

- **Visual buttons** for Rock 🪨, Paper 📄, Scissors ✂️, Bomb 💣
- **Real-time score tracking** and round display
- **Smart bomb button** - disables after use
- **Responsive design** with gradient background
- **Pure HTML/CSS/JavaScript** - no frameworks required