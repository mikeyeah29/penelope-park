' Regions always reference the owning sheet. Reject offscreen pieces before
' looking up the sheet, since only the visible end of an animal may be loaded.
function DrawPart(screen as Object, group as Object, pool as Object, id as Integer, x as Integer, y as Integer, factor as Float) as Boolean
    c = group.cells[id]
    px = x + int(c[5] * factor + 0.5)
    if px >= 1280 or px + c[3] * factor <= 0 then return true
    py = y + int(c[6] * factor + 0.5)
    return DrawRegion(screen, pool.live[group.images[c[0]]], id, c, 1, px, py, factor)
end function

function DrawHerd(screen as Object, cast as Object, pool as Object, ground as Integer, tick as Integer) as Boolean
    for each group in cast.groups
        origin = -ground
        if ground > group.bounds[1] then origin = origin + pool.rail
        if group.bounds[0] + origin < 1280 and group.bounds[1] + origin >= 0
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
                if actor.shadow <> invalid
                    if not DrawPart(screen, group, pool, actor.shadow, x, y, 1) then return false
                end if
                if group.name = "apatosaurus"
                    bite = group.events[0]
                    offset = pose - bite.pose
                    if offset >= 0 and offset < bite.cells.Count()
                        if not DrawPart(screen, group, pool, bite.cells[offset], origin, 0, 1) then return false
                    end if
                end if
                for each id in group.poses[pose]
                    if not DrawPart(screen, group, pool, id, x, y, actor.size) then return false
                end for
                if actor.turf <> invalid
                    if not DrawPart(screen, group, pool, actor.turf, x, y, 1) then return false
                    wave = actor.rings[pose]
                    if wave >= 0
                        if not DrawPart(screen, group, pool, wave, x, y, 1) then return false
                    end if
                end if
            end for
            for each id in group.after
                if not DrawPart(screen, group, pool, id, origin, 0, 1) then return false
            end for
        end if
    end for
    return true
end function
