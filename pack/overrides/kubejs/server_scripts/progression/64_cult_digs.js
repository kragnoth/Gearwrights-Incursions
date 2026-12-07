// Crimson dig sites (worldgen gen_i77: reality_incursions:cult_dig) - switch cultDigs in gh_progression_config.js.
// Cultists spawn only through the dig sites' spawn_overrides, and those natural spawns are let through only when a player
// within 48 blocks has completed Thaumaturge's Infusion research, and only in darkness (light <= 7): cultists have no
// spawn-placement rules of their own. Before that the sites stand empty. Portal-summoned cultists (mounds) are untouched.
// Thaumaturge's research is read through its API (PlayerResearchAccess.of(player).hasCompleted(id)).
let CULTISTS = ['thaumaturge:cultist_knight', 'thaumaturge:cultist_cleric', 'thaumaturge:cultist_ranger']
let CULT_GATE = 'thaumaturge:infusion'
let CULT_RANGE = 48

let $Research = null
let $RL = null
try {
    $Research = Java.loadClass('com.leclowndu93150.thaumaturge.api.capability.PlayerResearchAccess')
    $RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
} catch (e) {
    console.warn('[gearwrights] cultDigs: Thaumaturge research API not found, cultists stay off: ' + e)
}

function cultGateOpen(level, x, y, z) {
    if ($Research == null) return false
    let gate = $RL.parse(CULT_GATE)
    let players = level.players()
    for (let i = 0; i < players.size(); i++) {
        let p = players.get(i)
        if (p.isSpectator()) continue
        let dx = p.getX() - x, dy = p.getY() - y, dz = p.getZ() - z
        if (dx * dx + dy * dy + dz * dz > CULT_RANGE * CULT_RANGE) continue
        try {
            if ($Research.of(p).hasCompleted(gate)) return true
        } catch (e) {
            console.warn('[gearwrights] cultDigs: research check failed: ' + e)
        }
    }
    return false
}

CULTISTS.forEach(id => {
    EntityEvents.checkSpawn(id, event => {
        let C = global.GH_PROGRESSION
        if (!C || !C.cultDigs) return
        let type = String(event.type)
        if (type != 'NATURAL' && type != 'CHUNK_GENERATION') return
        let level = event.level
        let pos = event.block.pos
        let dark = level.getMaxLocalRawBrightness(pos) <= 7
        if (dark && cultGateOpen(level, event.x, event.y, event.z)) return
        event.cancel()
    })
})
