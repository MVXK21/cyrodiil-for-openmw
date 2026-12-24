-- Oblivion's loot lists: adds to the table 'add' what a list, or one item, gives a player of this level. With 'least', a list that has nothing for so
-- low a level gives its simplest things instead of nothing.
local D=require('scripts.cyrodiil.objects_data')
local function fill(add,what,n,level,depth,least)
  if what=='' or depth>9 then return end
  if what:sub(1,1)~='*' then for id in what:gmatch('[^+]+') do add[id]=(add[id] or 0)+n end;return end
  local l=D.lists[what];local each=math.floor(l[2]/2)%2==1 -- a list has a chance of nothing, then "all levels up to yours" and "roll for each item"
  for _=1,each and n or 1 do if math.random(0,99)>=l[1] then
    local best,c=0,{};for _,e in ipairs(l[3]) do if e[1]<=level and e[1]>best then best=e[1] end end
    if least and best==0 then for _,e in ipairs(l[3]) do if best==0 or e[1]<best then best=e[1] end end end;local top=math.max(level,least and best or 0)
    for _,e in ipairs(l[3]) do if e[1]<=top and (l[2]%2==1 or e[1]==best) then c[#c+1]=e end end
    if #c>0 then local e=c[math.random(#c)];fill(add,e[2],e[3]*(each and 1 or n),level,depth+1,least) end
  end end
end
return fill
