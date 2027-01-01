(function () {
  "use strict";

  const SUITS = ["tong", "tiao"];
  const SUIT_NAMES = { tong: "筒", tiao: "條" };
  const tileLabel = (tile) => `${SUIT_NAMES[tile.suit] || tile.suit}${tile.rank}`;
  const tileKey = (tile) => `${tile.suit}-${tile.rank}`;
  const copyTile = (tile) => ({ suit: tile.suit, rank: Number(tile.rank) });

  class BoardEditor {
    constructor(root, initialPayload = {}) {
      this.root = root;
      this.state = { hand: [], discard: [], ownPung: [], ownKong: [], visiblePung: [], visibleKong: [], selected: new Set() };
      this.onChange = () => {};
      this.bindActions();
      this.renderPalette();
      this.setPayload(initialPayload);
    }

    bindActions() {
      this.root.querySelectorAll("[data-board-move]").forEach((button) => {
        button.onclick = () => this.move(button.dataset.boardMove);
      });
      this.root.querySelectorAll("[data-board-group]").forEach((button) => {
        button.onclick = () => this.makeGroup(button.dataset.boardGroup);
      });
      this.root.querySelector("[data-board-clear]")?.addEventListener("click", () => {
        this.state.hand = [];
        this.state.discard = [];
        this.state.ownPung = [];
        this.state.ownKong = [];
        this.state.visiblePung = [];
        this.state.visibleKong = [];
        this.state.selected.clear();
        this.render();
      });
    }

    renderPalette() {
      const palette = this.root.querySelector("[data-board-palette]");
      if (!palette) return;
      palette.replaceChildren();
      for (const suit of SUITS) {
        const heading = document.createElement("div");
        heading.className = "board-suit";
        heading.textContent = SUIT_NAMES[suit];
        palette.append(heading);
        for (let rank = 1; rank <= 9; rank += 1) {
          const button = document.createElement("button");
          button.className = `board-palette-tile ${suit}`;
          button.textContent = `${rank}${SUIT_NAMES[suit]}`;
          button.onclick = () => {
            if (this.allTiles().filter((tile) => tile.suit === suit && tile.rank === rank).length >= 4) return;
            this.state.hand.push(this.makeTile({ suit, rank }));
            this.render();
          };
          palette.append(button);
        }
      }
    }

    makeTile(tile) {
      return { ...copyTile(tile), id: `${tileKey(tile)}-${Math.random().toString(36).slice(2, 8)}` };
    }

    setPayload(payload) {
      const group = (items, kind) => (items || []).filter((item) => item.kind === kind).map((item) => item.tiles.map((tile) => this.makeTile(tile)));
      this.state.hand = (payload.hand || []).map((tile) => this.makeTile(tile));
      this.state.discard = (payload.discards || []).map((tile) => this.makeTile(tile));
      this.state.ownPung = group(payload.own_melds, "pung");
      this.state.ownKong = group(payload.own_melds, "kong");
      this.state.visiblePung = group(payload.visible_melds, "pung");
      this.state.visibleKong = group(payload.visible_melds, "kong");
      this.state.selected.clear();
      this.render();
    }

    allTiles() {
      return [this.state.hand, this.state.discard, ...this.state.ownPung, ...this.state.ownKong, ...this.state.visiblePung, ...this.state.visibleKong].flat();
    }

    selectedTiles() {
      return this.allTiles().filter((tile) => this.state.selected.has(tile.id));
    }

    card(tile) {
      const card = document.createElement("button");
      card.type = "button";
      card.className = `board-tile ${tile.suit}`;
      card.classList.toggle("selected", this.state.selected.has(tile.id));
      card.innerHTML = `<strong>${tile.rank}</strong><small>${SUIT_NAMES[tile.suit]}</small>`;
      card.title = `選取${tileLabel(tile)}`;
      card.onclick = () => {
        if (this.state.selected.has(tile.id)) this.state.selected.delete(tile.id);
        else this.state.selected.add(tile.id);
        this.render();
      };
      return card;
    }

    renderRack(name, tiles) {
      const rack = this.root.querySelector(`[data-board-zone="${name}"]`);
      if (rack) rack.replaceChildren(...tiles.map((tile) => this.card(tile)));
    }

    renderGroups(name, groups) {
      const rack = this.root.querySelector(`[data-board-zone="${name}"]`);
      if (!rack) return;
      rack.replaceChildren(...groups.map((group) => {
        const wrapper = document.createElement("div");
        wrapper.className = "board-meld";
        wrapper.append(...group.map((tile) => this.card(tile)));
        return wrapper;
      }));
    }

    render() {
      this.renderRack("hand", this.state.hand);
      this.renderRack("discard", this.state.discard);
      this.renderGroups("own-pung", this.state.ownPung);
      this.renderGroups("own-kong", this.state.ownKong);
      this.renderGroups("visible-pung", this.state.visiblePung);
      this.renderGroups("visible-kong", this.state.visibleKong);
      const count = this.root.querySelector("[data-board-hand-count]");
      if (count) count.textContent = `${this.state.hand.length} 張`;
      this.onChange(this.toPayload());
    }

    removeSelected() {
      const ids = this.state.selected;
      this.state.hand = this.state.hand.filter((tile) => !ids.has(tile.id));
      this.state.discard = this.state.discard.filter((tile) => !ids.has(tile.id));
      for (const key of ["ownPung", "ownKong", "visiblePung", "visibleKong"]) {
        this.state[key] = this.state[key].map((group) => group.filter((tile) => !ids.has(tile.id))).filter((group) => group.length);
      }
    }

    move(target) {
      const picked = this.selectedTiles();
      if (!picked.length) return;
      this.removeSelected();
      if (target === "hand") this.state.hand.push(...picked);
      if (target === "discard") this.state.discard.push(...picked);
      this.state.selected.clear();
      this.render();
    }

    makeGroup(target) {
      const picked = this.selectedTiles();
      const expected = target.endsWith("pung") ? 3 : 4;
      if (picked.length !== expected || picked.some((tile) => tileKey(tile) !== tileKey(picked[0]))) return;
      this.removeSelected();
      this.state[target].push(picked);
      this.state.selected.clear();
      this.render();
    }

    toPayload() {
      const melds = (groups, kind) => groups.map((group) => ({ kind, tiles: group.map(copyTile) }));
      return {
        hand: this.state.hand.map(copyTile),
        own_melds: [...melds(this.state.ownPung, "pung"), ...melds(this.state.ownKong, "kong")],
        visible_melds: [...melds(this.state.visiblePung, "pung"), ...melds(this.state.visibleKong, "kong")],
        discards: this.state.discard.map(copyTile),
        active_players: [0, 1, 2, 3],
      };
    }
  }

  window.MahjongBoardEditor = BoardEditor;
})();
