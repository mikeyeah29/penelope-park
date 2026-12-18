' Dinosaur Valley 0.7. The last complete front buffer stays on screen if
' a prefetch misses its deadline. Never swap a partially rendered frame.
sub RunScreenSaver()
    scene = ParseJson(ReadAsciiFile("pkg:/route.json"))
    cast = ParseJson(ReadAsciiFile("pkg:/cast.json"))
    fx = ParseJson(ReadAsciiFile("pkg:/effects.json"))
    if scene = invalid or cast = invalid or fx = invalid then return
    pool = NewStream(scene)
    if pool = invalid then return
    if not RequestWindow(pool, 0) then return
    plants = {}
    for each plant in scene.plants
        if not plants.DoesExist(plant.name)
            plants[plant.name] = CreateObject("roBitmap", "pkg:/images/" + plant.name + ".png")
            if plants[plant.name] = invalid then return
        end if
    end for
    ridge = CreateObject("roBitmap", "pkg:/images/ridge.png")
    leaves = CreateObject("roBitmap", "pkg:/images/leaves.png")
    if ridge = invalid or leaves = invalid then return
    pool.live.leaves = {bitmap:leaves, parts:[]}
    if not ReceiveTextures(pool, true) then return
    screen = CreateObject("roScreen", true, 1280, 720)
    if screen = invalid then return
    clock = CreateObject("roTimespan")
    stats = {previous:0, intervals:[], missed:0}
    clock.Mark()
    while true
        ms = clock.TotalMilliseconds()
        phase = (ms mod scene.duration) / scene.duration
        ground = int(scene.travel * phase + 0.5) mod scene.travel
        distant = int(scene.far * phase + 0.5) mod scene.far
        front = int(scene.near * phase + 0.5) mod scene.near
        tick = int(ms / 1000.0 * cast.fps)
        if not RequestWindow(pool, ground) then return
        if not ReceiveTextures(pool, false) then return
        complete = DrawLandscape(screen, scene, pool, ridge, distant, ground)
        if complete and pool.live.water <> invalid
            complete = DrawCues(screen, fx.water, fx.waterCells, pool.live.water, ground, scene.travel, tick)
        end if
        if complete then complete = DrawHerd(screen, cast, pool, ground, tick)
        if complete
            for each plant in scene.plants
                x = (plant.x - front + scene.near) mod scene.near
                if x + plant.w > scene.near then x = x - scene.near
                if x < 1280 then screen.DrawObject(x, plant.y, plants[plant.name])
            end for
            complete = DrawCues(screen, fx.leaves, fx.leavesCells, pool.live.leaves, front, scene.near, tick)
        end if
        if complete
            screen.SwapBuffers()
            if scene.debug then RecordFrame(stats, clock.TotalMilliseconds(), ground)
        else
            stats.missed = stats.missed + 1
            if pool.pending.Count() = 0
                print "M7 incomplete frame at "; ground
                return
            end if
        end if
        ' Use a short clock epoch so weeks of playback do not accumulate drift.
        second = ms mod 1000
        deadline = int((int(second * scene.displayfps / 1000) + 1) * 1000 / scene.displayfps + 0.999)
        delay = deadline - second - (clock.TotalMilliseconds() - ms)
        if delay > 0 then sleep(delay)
    end while
end sub

function DrawLandscape(screen as Object, scene as Object, pool as Object, ridge as Object, distant as Integer, ground as Integer) as Boolean
    screen.SetAlphaEnable(false)
    screen.DrawObject(-distant, 0, ridge)
    if scene.far - distant < 1280 then screen.DrawObject(scene.far - distant, 0, ridge)
    screen.SetAlphaEnable(true)
    index = int(ground / scene.tile)
    dx = -(ground mod scene.tile)
    while dx < 1280
        entry = pool.live[scene.tiles[index]]
        if entry = invalid then return false
        if entry.bitmap = invalid then return false
        screen.DrawObject(dx, 0, entry.bitmap)
        dx = dx + scene.tile
        index = (index + 1) mod scene.tiles.Count()
    end while
    return true
end function

function DrawCues(screen as Object, cues as Object, cells as Object, entry as Object, camera as Integer, rail as Integer, tick as Integer) as Boolean
    for each cue in cues
        x = (cue.x - camera + rail) mod rail
        if x + cue.width > rail then x = x - rail
        if x < 1280
            phase = (tick + cue.phase) mod cue.period
            if cue.pulse
                index = phase
            else
                index = int(phase * cue.count / cue.period)
            end if
            if index < cue.count
                id = cue.first + index
                if not DrawRegion(screen, entry, id, cells[id], 0, x, cue.y, 1) then return false
            end if
        end if
    end for
    return true
end function

sub RecordFrame(stats as Object, nowMs as Integer, ground as Integer)
    if stats.previous > 0 then stats.intervals.Push(nowMs - stats.previous)
    stats.previous = nowMs
    if stats.intervals.Count() = 150
        times = stats.intervals
        times.Sort()
        print "M7 ground "; ground; " median "; (times[74]+times[75])/2; " p95 "; times[142]; " max "; times[149]; " holds "; stats.missed
        stats.intervals = []
        stats.missed = 0
    end if
end sub
