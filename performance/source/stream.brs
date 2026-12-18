' All dynamically loaded images come from the local package. A texture
' owns its lazily created regions, so evicting it also drops those handles.
function NewStream(scene as Object) as Object
    port = CreateObject("roMessagePort")
    mgr = CreateObject("roTextureManager")
    if mgr = invalid or port = invalid then return invalid
    mgr.SetMessagePort(port)
    return {port:port, mgr:mgr, live:{}, pending:{}, debug:scene.debug, windows:scene.windows, rail:scene.travel, remaining:0, last:0}
end function

function RequestWindow(pool as Object, ground as Integer) as Boolean
    moved = (ground - pool.last + pool.rail) mod pool.rail
    if moved < pool.remaining then return true
    pool.last = ground
    pool.remaining = pool.rail
    wanted = []
    for each name in pool.windows
        span = pool.windows[name]
        age = (ground - span[0] + pool.rail) mod pool.rail
        entry = pool.live[name]
        if age < span[1]
            distance = span[1] - age
            if entry = invalid then wanted.Push(name)
        else
            distance = pool.rail - age
            if entry <> invalid
                if entry.request <> invalid
                    pool.pending.Delete(entry.request.GetId().ToStr())
                    pool.mgr.CancelRequest(entry.request)
                end if
                pool.live.Delete(name)
                pool.mgr.UnloadBitmap(entry.uri)
            end if
        end if
        if distance < pool.remaining then pool.remaining = distance
    end for
    ' Evict first, even after a long skipped interval.
    for each name in wanted
        uri = "pkg:/images/" + name + ".png"
        req = CreateObject("roTextureRequest", uri)
        if req = invalid then return false
        req.SetAsync(true)
        pool.live[name] = {request:req, uri:uri, parts:[], bitmap:invalid}
        pool.pending[req.GetId().ToStr()] = name
        pool.mgr.RequestTexture(req)
        if pool.debug then print "M7 request "; name; " ground "; ground
    end for
    return true
end function

function ReceiveTextures(pool as Object, startup as Boolean) as Boolean
    while pool.pending.Count() > 0
        if startup
            event = pool.port.WaitMessage(15000)
        else
            event = pool.port.GetMessage()
        end if
        if event = invalid then return not startup
        if type(event) = "roTextureRequestEvent"
            id = event.GetId().ToStr()
            name = pool.pending[id]
            if name <> invalid
                state = event.GetState()
                if state = 3
                    entry = pool.live[name]
                    entry.bitmap = event.GetBitmap()
                    if entry.bitmap = invalid then return false
                    entry.request = invalid
                    pool.pending.Delete(id)
                    if pool.debug then print "M7 ready "; name
                else if state >= 4
                    print "M7 texture failure "; name; " state "; state
                    return false
                end if
            end if
        end if
    end while
    return true
end function

function DrawRegion(screen as Object, entry as Dynamic, index as Integer, cell as Object, first as Integer, x as Integer, y as Integer, scale as Float) as Boolean
    if entry = invalid then return false
    if entry.bitmap = invalid then return false
    part = entry.parts[index]
    if part = invalid
        part = CreateObject("roRegion", entry.bitmap, cell[first], cell[first+1], cell[first+2], cell[first+3])
        if part = invalid then return false
        if first = 1 then part.SetScaleMode(1)
        entry.parts[index] = part
    end if
    if scale = 1
        screen.DrawObject(x, y, part)
    else
        screen.DrawScaledObject(x, y, scale, scale, part)
    end if
    return true
end function
