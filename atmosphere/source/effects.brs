' Keep the foreground in memory. Water is only needed near the shore.
function EffectRegions(name as String, cells as Object) as Object
    sheet = LoadArt(name)
    if sheet = invalid then return invalid
    regions = []
    for each cell in cells
        part = CreateObject("roRegion", sheet, cell[0], cell[1], cell[2], cell[3])
        if part = invalid then return invalid
        regions.Push(part)
    end for
    return regions
end function

function PrepareWater(fx as Object, ground as Integer) as Boolean
    if ground < fx.shoreEnd or ground >= fx.preload
        if fx.pool = invalid then fx.pool = EffectRegions("water", fx.waterCells)
        return fx.pool <> invalid
    end if
    fx.pool = invalid
    return true
end function

sub DrawCues(screen as Object, cues as Object, parts as Object, camera as Integer, rail as Integer, tick as Integer)
    for each cue in cues
        x = (cue.x - camera + rail) mod rail
        if x + cue.width > rail then x = x - rail
        if x < 1280
            phase = (tick + cue.phase) mod cue.period
            if cue.pulse = true
                index = phase
            else
                index = int(phase * cue.count / cue.period)
            end if
            if index < cue.count then screen.DrawObject(x, cue.y, parts[cue.first + index])
        end if
    end for
end sub
