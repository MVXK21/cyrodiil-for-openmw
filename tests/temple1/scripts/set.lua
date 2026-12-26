return function(go,cast,pic,add,T,guild)
 go('Leyawiin',{T.Leyawiin.x,T.Leyawiin.y-900,T.Leyawiin.z+300,T.Leyawiin.cell});cast('spell','almsivi intervention');pic('almsivi');cast('spell','mark');cast('scroll','sc_almsiviintervention');cast('spell','divine intervention');pic('leyawiin');cast('spell','recall')
 go('Bravil guild hall',guild['Bravil']);cast('spell','almsivi intervention');cast('spell','divine intervention');pic('bravil')
 go('Anvil guild hall',guild['Anvil']);cast('spell','divine intervention');pic('anvil');cast('spell','recall')
 go('Seyda Neen',{-11200,-71000,400,0});cast('spell','divine intervention');cast('spell','almsivi intervention');cast('spell','recall')
end
