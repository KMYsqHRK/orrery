"""Exit one agent from its own roster row, in a disposable browser."""

from test_cockpit_tour import tour_browser  # noqa: F401  (fixture)

SETUP = '''
  const original=window.fetch,lease=beginBackendOperation,posts=[];
  const agent=(name,extra={})=>({name,category:'agent',running:true,act_state:'wait',
    session_action_revision:'rev-'+name,...extra});
  beginBackendOperation=async()=>()=>{};
  let reply={ok:true,json:async()=>({ok:true})};
  window.fetch=async(url,options)=>{
    if(String(url)==='/api/exit'){posts.push(JSON.parse(options.body));return reply;}
    return {ok:false,status:404,json:async()=>({})};
  };
  liveRosterAgents=[agent('CopperFixture'),agent('QuartzFixture'),agent('BeaconFixture',{lifecycle:'persistent'})];
  renderRoster();
  const button=name=>tiles.get(name).querySelector('.roster-exit');
  const tick=()=>new Promise(resolve=>setTimeout(resolve,30));
'''
TEARDOWN = 'finally{window.fetch=original;beginBackendOperation=lease;disarmRowExit();}'


def test_row_exit_needs_two_presses_and_ends_only_that_agent(tour_browser):  # noqa: F811
    _, evaluate = tour_browser
    result = evaluate('''(async()=>{''' + SETUP + '''try{
      const copper=button('CopperFixture'),selected=selectedAgent;
      const before=copper.getBoundingClientRect().right;
      copper.click();
      const armed={posts:posts.length,arm:copper.classList.contains('arm'),
        label:copper.getAttribute('aria-label'),text:copper.innerText,
        still:Math.abs(copper.getBoundingClientRect().right-before)<1};
      button('QuartzFixture').click();
      const moved=[copper.classList.contains('arm'),button('QuartzFixture').classList.contains('arm'),posts.length];
      copper.click();copper.click();await tick();
      return {armed,moved,posts,pending:pendingAgentAction('CopperFixture'),
        hidden:copper.hidden,other:pendingAgentAction('QuartzFixture')||null,
        persistent:button('BeaconFixture').hidden,opened:selectedAgent!==selected,
        keys:[...tiles.get('QuartzFixture').querySelector('.crow1').children].slice(-3).map(item=>item.classList[item.classList.length-1])};
    }''' + TEARDOWN + '''})()''')
    assert result['armed'] == dict(posts=0, arm=True, label='Confirm exit of CopperFixture', text='Exit?', still=True)
    assert result['moved'] == [False, True, 0]
    assert result['posts'] == [dict(session='CopperFixture', expected_start='rev-CopperFixture')]
    assert result['pending'] == 'Exiting' and result['hidden'] and result['other'] is None
    assert result['persistent'] and not result['opened']
    assert result['keys'] == ['roster-exit', 'roster-edit-toggle', 'pin-toggle']


def test_row_exit_never_shares_space_with_the_other_keys(tour_browser):  # noqa: F811
    _, evaluate = tour_browser
    result = evaluate('''(async()=>{''' + SETUP + '''try{
      const row=tiles.get('CopperFixture').querySelector('.crow1');
      const overlaps=()=>{
        const keys=[...row.querySelectorAll('button')].map(key=>[key.className,key.getBoundingClientRect()])
          .filter(([,box])=>box.width);
        return keys.flatMap(([a,x],i)=>keys.slice(i+1).filter(([,y])=>x.left<y.right&&y.left<x.right).map(([b])=>[a,b]));
      };
      const shown=()=>row.querySelector('.name-copy').getBoundingClientRect().width>0;
      const idle=[overlaps(),shown()];
      button('CopperFixture').click();
      return {idle,armed:[overlaps(),shown()]};
    }''' + TEARDOWN + '''})()''')
    assert result == dict(idle=[[], True], armed=[[], False])


def test_row_exit_disarms_and_reports_a_refusal(tour_browser):  # noqa: F811
    _, evaluate = tour_browser
    result = evaluate('''(async()=>{''' + SETUP + '''try{
      const copper=button('CopperFixture');
      copper.click();
      copper.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true,cancelable:true}));
      const escaped=copper.classList.contains('arm');
      reply={ok:false,status:409,json:async()=>({ok:false,error:'session changed'})};
      copper.click();copper.click();await tick();
      return {escaped,toast:toastEl.textContent,pending:pendingAgentAction('CopperFixture')||null,hidden:copper.hidden};
    }''' + TEARDOWN + '''})()''')
    assert result['escaped'] is False
    assert 'Exit failed for CopperFixture' in result['toast'] and 'session changed' in result['toast']
    assert result['pending'] is None and result['hidden'] is False
