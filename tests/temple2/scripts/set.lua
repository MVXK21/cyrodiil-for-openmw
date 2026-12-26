-- pictures a moment after the spell: the game's message may only show for Almsivi Intervention
return function(go,cast,pic,add,T,guild,quick)
 local B={25777,146126,26187,0x3508}
 go('Bruma',B);quick('first','spell','divine intervention');quick('second','spell','divine intervention')
 go('Bruma',B);quick('third','spell','divine intervention');quick('forbidden','spell','almsivi intervention')
end
