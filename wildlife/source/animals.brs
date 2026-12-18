' Animation uses elapsed time across the wrap. Only off-camera walkers
' return to their starting marks. The two meadow animals share one atlas.
function PrepareHerd(cast as Object, ground as Integer) as Boolean
    for each group in cast.groups
        distance = (ground - group.bounds[0] + 6480) mod 6480
        needed = distance <= group.bounds[1] - group.bounds[0] or distance >= 6480 - 1430
        if not needed
            group.regions = invalid
        else if group.regions = invalid
            sheets = []
            for each name in group.images
                img = LoadArt(name)
                if img = invalid then return false
                sheets.Push(img)
            end for
            group.regions = []
            for each c in group.cells
                part = CreateObject("roRegion", sheets[c[0]], c[1], c[2], c[3], c[4])
                if part = invalid then return false
                part.SetScaleMode(1)
                group.regions.Push(part)
            end for
        end if
    end for
    return true
end function

sub DrawPart(screen as Object, group as Object, id as Integer, x as Integer, y as Integer, factor as Float)
    c = group.cells[id]
    px = x + int(c[5] * factor + 0.5)
    py = y + int(c[6] * factor + 0.5)
    if px >= 1280 or px + c[3] * factor <= 0 then return
    if factor = 1
        screen.DrawObject(px, py, group.regions[id])
    else
        screen.DrawScaledObject(px, py, factor, factor, group.regions[id])
    end if
end sub

sub DrawHerd(screen as Object, cast as Object, ground as Integer, elapsed as Integer)
    tick = int(elapsed / 1000.0 * cast.fps)
    for each group in cast.groups
        if group.regions <> invalid
            origin = -ground
            if ground > group.bounds[1] then origin = origin + 6480
            for each actor in group.actors
                localTick = (tick + actor.phase) mod actor.period
                lo = 0
                hi = actor.steps.Count() - 1
                while lo < hi
                    midIndex = int((lo + hi) / 2)
                    if localTick < actor.steps[midIndex][0]
                        hi = midIndex
                    else
                        lo = midIndex + 1
                    end if
                end while
                segment = actor.steps[lo]
                startTick = 0
                if lo > 0 then startTick = actor.steps[lo - 1][0]
                clip = group.clips[segment[1]]
                duration = segment[0] - startTick
                age = localTick - startTick
                pose = clip.first + int(age * clip.count / duration)
                advance = segment[2] + age * clip.stride / duration
                x = origin + actor.x + int(advance * actor.size + 0.5)
                y = actor.y
                if actor.shadow <> invalid then DrawPart(screen, group, actor.shadow, x, y, 1)
                for each id in group.poses[pose]
                    DrawPart(screen, group, id, x, y, actor.size)
                end for
                if actor.turf <> invalid
                    DrawPart(screen, group, actor.turf, x, y, 1)
                    wave = actor.rings[pose]
                    if wave >= 0 then DrawPart(screen, group, wave, x, y, 1)
                end if
                if group.name = "apatosaurus"
                    bite = group.events[0]
                    offset = pose - bite.pose
                    if offset >= 0 and offset < bite.cells.Count()
                        DrawPart(screen, group, bite.cells[offset], origin, 0, 1)
                    end if
                end if
            end for
            for each id in group.after
                DrawPart(screen, group, id, origin, 0, 1)
            end for
        end if
    end for
end sub
