' M4 landscape. The ridge and small foreground cutouts stay resident.
' Each rail makes one complete independent revolution in three minutes.
sub RunScreenSaver()
    scene = ParseJson(ReadAsciiFile("pkg:/route.json"))
    if scene = invalid then return
    ridge = LoadArt("ridge")
    if ridge = invalid then return
    plants = {}
    for each plant in scene.plants
        if not plants.DoesExist(plant.name)
            plants[plant.name] = LoadArt(plant.name)
            if plants[plant.name] = invalid then return
        end if
    end for
    cache = {}
    if not RefreshTiles(scene, cache, 0) then return
    first = 0
    screen = CreateObject("roScreen", true, 1280, 720)
    if screen = invalid then return
    clock = CreateObject("roTimespan")
    clock.Mark()
    period = 1000.0 / scene.displayfps
    previous = 0
    longest = 0
    total = 0
    count = 0
    while true
        elapsed = clock.TotalMilliseconds()
        phase = (elapsed mod scene.duration) / scene.duration
        ground = int(scene.travel * phase + 0.5) mod scene.travel
        distant = int(scene.far * phase + 0.5) mod scene.far
        front = int(scene.near * phase + 0.5) mod scene.near
        index = int(ground / scene.tile)
        if first <> index
            if not RefreshTiles(scene, cache, index) then return
            first = index
        end if
        screen.SetAlphaEnable(false)
        screen.DrawObject(-distant, 0, ridge)
        if scene.far - distant < 1280 then screen.DrawObject(scene.far - distant, 0, ridge)
        screen.SetAlphaEnable(true)
        dx = -(ground mod scene.tile)
        while dx < 1280
            screen.DrawObject(dx, 0, cache[scene.tiles[index]])
            dx = dx + scene.tile
            index = (index + 1) mod scene.tiles.Count()
        end while
        for each plant in scene.plants
            x = (plant.x - front + scene.near) mod scene.near
            if x + plant.w > scene.near then x = x - scene.near
            if x < 1280 then screen.DrawObject(x, plant.y, plants[plant.name])
        end for
        screen.SwapBuffers()
        if scene.debug
            stamp = clock.TotalMilliseconds()
            delta = stamp - previous
            previous = stamp
            if delta > longest then longest = delta
            total = total + delta
            count = count + 1
            if count = 150
                print "M4 frame ms mean "; total / count; " max "; longest; " tiles "; cache.Count()
                total = 0
                count = 0
                longest = 0
            end if
        end if
        deadline = int((int(elapsed / period) + 1) * period + 0.999)
        delay = deadline - clock.TotalMilliseconds()
        if delay > 0 then sleep(delay)
    end while
end sub

function LoadArt(id as String) as Object
    bmp = CreateObject("roBitmap", "pkg:/images/" + id + ".png")
    if bmp = invalid then print "Missing bitmap "; id
    return bmp
end function

function RefreshTiles(scene as Object, cache as Object, first as Integer) as Boolean
    ' A 1280 px viewport can intersect three 720 px tiles. Keep one extra
    ' ahead. Evict first so even a skipped interval cannot grow the cache.
    n = scene.tiles.Count()
    for i = 0 to n - 1
        if (i - first + n) mod n >= 4 then cache.Delete(scene.tiles[i])
    end for
    for i = 0 to 3
        key = scene.tiles[(first + i) mod n]
        if not cache.DoesExist(key)
            cache[key] = LoadArt(key)
            if cache[key] = invalid then return false
            if scene.debug then print "Loaded "; key
        end if
    end for
    return true
end function
