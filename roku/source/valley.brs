sub RunScreenSaver()
    shot = ParseJson(ReadAsciiFile("pkg:/shot.json"))
    if shot = invalid then return
    art = {}
    for each file in shot.images
        bmp = CreateObject("roBitmap", "pkg:/images/" + file + ".png")
        if bmp = invalid
            print "Could not load "; file
            return
        end if
        art[file] = bmp
    end for
    for each cell in shot.cells
        cell.region = CreateObject("roRegion", art[cell.sheet], cell.x, cell.y, cell.w, cell.h)
        if cell.region = invalid then return
        cell.region.SetScaleMode(1)
    end for

    screen = CreateObject("roScreen", true, 1280, 720)
    if screen = invalid then return
    clock = CreateObject("roTimespan")
    clock.Mark()
    previous = 0
    n = 0
    longest = 0
    total = 0
    frameMs = 1000.0 / shot.displayfps
    while true
        nowMs = clock.TotalMilliseconds()
        t = nowMs mod shot.duration
        camera = shot.travel * (t / (shot.duration - frameMs))
        if camera > shot.travel then camera = shot.travel
        ground = int(camera + 0.5)
        screen.SetAlphaEnable(false)
        screen.DrawObject(-int(camera * shot.farRate + 0.5), 0, art.ridge)
        screen.SetAlphaEnable(true)
        screen.DrawObject(-ground, shot.bankY, art.bank0)
        screen.DrawObject(shot.tileWidth - ground, shot.bankY, art.bank1)
        tick = int(t * shot.fps / 1000)
        for each actor in shot.actors
            x = actor.x - ground
            if x > -120 and x < 1400
                screen.DrawObject(x - 68, actor.y - 18, art[actor.shadow])
                pose = shot.cells[actor.frames[tick]]
                screen.DrawScaledObject(x + int(pose.dx * actor.size + 0.5), actor.y + int(pose.dy * actor.size + 0.5), actor.size, actor.size, pose.region)
                screen.DrawObject(x - 32, actor.y - 7, art[actor.turf])
                r = actor.rings[tick]
                if r >= 0
                    wave = shot.cells[r]
                    screen.DrawObject(x + wave.dx, actor.y + wave.dy, wave.region)
                end if
            end if
        end for
        nearX = int(camera * shot.nearRate + 0.5)
        for each fern in shot.ferns
            screen.DrawObject(fern.x - nearX, fern.y, art.bracken)
        end for
        screen.SwapBuffers()
        if shot.debug
            stamp = clock.TotalMilliseconds()
            delta = stamp - previous
            previous = stamp
            total = total + delta
            if delta > longest then longest = delta
            n = n + 1
            if n = 150
                print "Dinosaur Valley 150 frames, mean ms "; total / n; " max "; longest
                n = 0
                total = 0
                longest = 0
            end if
        end if
        ' Skip missed deadlines. The 25-second reset is deliberate for M2.
        deadline = int((int(nowMs / frameMs) + 1) * frameMs + 0.999)
        delay = deadline - clock.TotalMilliseconds()
        if delay > 0 then sleep(delay)
    end while
end sub
