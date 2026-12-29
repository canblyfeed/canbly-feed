{const G='#1c3d2f',Y=v=>430-v*1.7,p=(d,a='')=>'<path d="'+d+'" '+a+'/>';
const dim=(x,v,n)=>p('M'+x+' '+Y(0)+'V'+Y(v)+'M'+(x-7)+' '+Y(v)+'h14','stroke="#6f8a7b" stroke-width="1.200"')+'<text x="'+(x+12)+'" y="'+(Y(v)-12)+'" font-size="15" fill="#4d5f56" stroke="none">'+n+'</text><text x="'+(x+12)+'" y="'+(Y(v)+18)+'" font-size="24" font-weight="500" fill="'+G+'" stroke="none">'+v+'</text>';
let t='<g fill="none" stroke="'+G+'" stroke-width="1.100" stroke-linejoin="round" stroke-linecap="round">'+p('M0 '+Y(0)+'H1200M0 '+Y(230)+'H1200','stroke-width="1.100"');
t+='<rect x="70" y="'+(Y(30)-11)+'" width="34" height="22" rx="4" fill="#fff"/>'+p('M80 '+(Y(30)-3)+'v6M94 '+(Y(30)-3)+'v6');
t+=p('M196 '+Y(0)+'V'+Y(88)+'M196 '+Y(45)+'H246V'+Y(0))+p('M222 '+Y(74)+'H402V'+Y(70)+'H222ZM234 '+Y(70)+'V'+Y(0)+'M388 '+Y(70)+'V'+Y(0),'fill="#fff"');
t+='<rect x="500" y="'+Y(82)+'" width="200" height="'+82*1.7+'" fill="#fff"/>'+p('M492 '+Y(86)+'H708V'+Y(82)+'H492Z','fill="#dfe5e1"')+p('M600 '+Y(82)+'V'+Y(0)+'M590 '+Y(66)+'v26M610 '+Y(66)+'v26M640 '+Y(86)+'v-42q0-15 -15 -15t-15 15v6');
t+='<rect x="806" y="'+(Y(120)-15)+'" width="22" height="30" rx="4" fill="#fff"/>'+p('M812 '+Y(120)+'h10');
t+='<rect x="920" y="'+Y(210)+'" width="150" height="'+210*1.7+'" fill="#fff"/>'+p('M936 '+Y(0)+'V'+Y(203)+'H1054V'+Y(0))+'<circle cx="1040" cy="'+Y(98)+'" r="5"/>';
t+=dim(124,30,'콘센트')+dim(418,74,'식탁')+dim(724,86,'싱크대')+dim(846,120,'스위치')+dim(1086,210,'문')+'<text x="0" y="'+(Y(230)-12)+'" font-size="15" fill="#4d5f56" stroke="none">천장 <tspan font-size="24" font-weight="500" fill="'+G+'">230</tspan> cm</text></g>';
$('elv').innerHTML=t;
const B=[['싱크대','허리를 숙이고 설거지합니다','허리를 펴고 설거지합니다'],['신발장','신발이 현관 바닥에 쌓입니다','식구들 신발이 다 들어갑니다'],['침대 옆 스위치','불을 끄러 다시 일어납니다','누워서 손을 뻗어 끕니다'],['식탁 뒤쪽 길','의자를 빼면 못 지나갑니다','앉아 있어도 뒤로 지나갑니다'],['콘센트','긴 전선을 바닥에 깔고 씁니다','쓰는 자리에 바로 꽂습니다']];
$('ba').innerHTML='<div role="row" class="h"><span role="columnheader">재는 곳</span><span role="columnheader">재지 않으면</span><span role="columnheader">재고 나면</span></div>'+B.map(r=>'<div role="row"><h3 role="rowheader">'+r[0]+'</h3><p role="cell">'+r[1]+'</p><p role="cell"><b>'+r[2]+'</b></p></div>').join('')}
