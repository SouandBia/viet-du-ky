import { useEffect, useRef, useState } from 'react'
import Phaser from 'phaser'
import type { Avatar, Scene, SceneObject } from '../types/game'

const TILE = 32
const colors: Record<string, number> = { mentor: 0x36614a, counter: 0xb7753f, dryer: 0xc99b53, crate: 0x956538, planter: 0x668650, bench: 0x8a5234 }
const capes: Record<Avatar, number> = { jade: 0x207b57, clay: 0xb54e36, indigo: 0x4f5891 }
const actions = { lesson: 'Nói chuyện với nghệ nhân', shop: 'Tới quầy hàng', production: 'Dùng giàn phơi' }
export type Interaction = keyof typeof actions
export type Tile = { x: number; y: number }

function adjacent(tile: Tile, object: SceneObject) {
  const gapX = Math.max(object.x - tile.x, tile.x - (object.x + object.width - 1), 0)
  const gapY = Math.max(object.y - tile.y, tile.y - (object.y + object.height - 1), 0)
  return gapX + gapY === 1
}

export function WorkshopGame({ scene, avatar, onInteract }: {
  scene: Scene; avatar: Avatar; onInteract: (action: Interaction, tile: Tile) => void
}) {
  const parent = useRef<HTMLDivElement>(null)
  const actionState = useRef<{ action: Interaction; tile: Tile } | null>(null)
  const handler = useRef(onInteract)
  const [hint, setHint] = useState<Interaction | null>(null)
  const [position, setPosition] = useState<Tile>({ x: scene.entrance[0], y: scene.entrance[1] })
  useEffect(() => { handler.current = onInteract }, [onInteract])
  useEffect(() => {
    const element = parent.current
    if (!element) return
    let currentX = -1, currentY = -1
    let actor: Phaser.Physics.Arcade.Sprite
    let arrows: Phaser.Types.Input.Keyboard.CursorKeys
    let walk: Record<string, Phaser.Input.Keyboard.Key>
    let keyboard: Phaser.Input.Keyboard.KeyboardPlugin | null
    const interactive = scene.objects.filter((object) => object.interaction)
    const act = () => {
      const intent = actionState.current
      if (intent) handler.current(intent.action, intent.tile)
    }
    const canMove = () => !document.activeElement?.matches('input, textarea, select')
    const game = new Phaser.Game({
      type: Phaser.CANVAS, parent: element, pixelArt: true, banner: false, audio: { noAudio: true },
      width: scene.width * TILE, height: scene.height * TILE,
      physics: { default: 'arcade', arcade: { gravity: { x: 0, y: 0 } } },
      scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
      scene: {
        create(this: Phaser.Scene) {
          keyboard = this.input.keyboard
          const ground = this.add.graphics()
          const walls = this.physics.add.staticGroup()
          for (let y = 0; y < scene.height; y++) {
            for (let x = 0; x < scene.width; x++) {
              const border = x === 0 || y === 0 || x === scene.width - 1 || y === scene.height - 1
              ground.fillStyle(border ? 0x775337 : (x + y) % 2 === 0 ? 0xddbc7f : 0xe2c58b)
              ground.fillRect(x * TILE, y * TILE, TILE, TILE)
              ground.fillStyle(border ? 0xa97a47 : 0xc7a16c)
              ground.fillRect(x * TILE, y * TILE + 30, TILE, 2)
              if (border) {
                const wall = this.add.rectangle(x * TILE + 16, y * TILE + 16, TILE, TILE, 0xffffff, 0)
                this.physics.add.existing(wall, true)
                walls.add(wall)
              }
            }
          }
          ground.fillStyle(0x9d6c49)
          ground.fillRect(47, 282, 59, 36)
          ground.fillStyle(0xb77e50)
          ground.fillRect(51, 286, 51, 28)
          for (const object of scene.objects) {
            const width = object.width * TILE, height = object.height * TILE
            const x = object.x * TILE, y = object.y * TILE
            ground.fillStyle(0x6d4b32, 0.35)
            ground.fillRect(x + 4, y + 9, width, height - 5)
            ground.fillStyle(colors[object.asset_id] ?? 0x605247)
            ground.fillRect(x + 2, y + 2, width - 4, height - 7)
            ground.fillStyle(0xffffff, 0.28)
            ground.fillRect(x + 4, y + 3, width - 8, 4)
            if (object.asset_id === 'mentor') {
              ground.fillStyle(0x432d2b)
              ground.fillRect(x + 7, y + 1, 18, 10)
              ground.fillStyle(0xf5c794)
              ground.fillRect(x + 9, y + 7, 14, 11)
            }
            if (object.asset_id === 'dryer') {
              for (let j = 9; j < height - 6; j += 11) {
                ground.fillStyle(0xe97e3c)
                ground.fillRect(x + 9, y + j, width - 18, 5)
              }
            }
            if (object.collision) {
              const block = this.add.rectangle(x + width / 2, y + height / 2, width, height, 0xffffff, 0)
              this.physics.add.existing(block, true)
              walls.add(block)
            }
          }
          const pixels = this.make.graphics({ x: 0, y: 0 }, false)
          pixels.fillStyle(0x44332b).fillRect(5, 0, 14, 9)
          pixels.fillStyle(0xf6bf88).fillRect(6, 6, 12, 9)
          pixels.fillStyle(capes[avatar]).fillRect(3, 15, 18, 12)
          pixels.fillStyle(0x44332b).fillRect(5, 26, 5, 4).fillRect(14, 26, 5, 4)
          pixels.generateTexture('traveler', 24, 30)
          pixels.destroy()
          actor = this.physics.add.sprite(scene.entrance[0] * TILE + 16, scene.entrance[1] * TILE + 16, 'traveler')
          actor.setBodySize(18, 21).setCollideWorldBounds(true)
          this.physics.add.collider(actor, walls)
          if (this.input.keyboard) {
            arrows = this.input.keyboard.createCursorKeys()
            walk = this.input.keyboard.addKeys('W,A,S,D') as Record<string, Phaser.Input.Keyboard.Key>
            this.input.keyboard.on('keydown-E', (event: KeyboardEvent) => {
              if (!event.repeat && canMove()) act()
            })
          }
          this.game.canvas.setAttribute('aria-label', 'Sân chơi 2D')
        },
        update() {
          if (!actor || !arrows) return
          const allowed = canMove()
          const dx = allowed ? Number(arrows.right.isDown || walk.D.isDown) - Number(arrows.left.isDown || walk.A.isDown) : 0
          const dy = allowed ? Number(arrows.down.isDown || walk.S.isDown) - Number(arrows.up.isDown || walk.W.isDown) : 0
          const speed = dx && dy ? 86 : 120
          actor.setVelocity(dx * speed, dy * speed)
          const x = Math.floor(actor.x / TILE), y = Math.floor(actor.y / TILE)
          if (x === currentX && y === currentY) return
          currentX = x; currentY = y
          const tile = { x, y }
          const target = interactive.find((object) => adjacent(tile, object))
          const action = target?.interaction ?? null
          actionState.current = action ? { action, tile } : null
          setPosition(tile); setHint(action)
        }
      }
    })
    return () => {
      keyboard?.removeAllListeners()
      actionState.current = null
      game.destroy(true)
    }
  }, [scene, avatar])

  return <div>
    <div className="game-frame" ref={parent} tabIndex={0} />
    <div className="game-hud">
      <span>WASD hoặc phím mũi tên · E để tương tác</span>
      <output aria-label="Vị trí nhân vật">{position.x}, {position.y}</output>
      {hint && <button onClick={() => {
        const intent = actionState.current
        if (intent) onInteract(intent.action, intent.tile)
      }}>{actions[hint]}</button>}
    </div>
  </div>
}
