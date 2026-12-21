"""Each live roster row names the repository (working folder) its agent is in."""

from test_cockpit_tour import tour_browser  # noqa: F401  (fixture)


def test_roster_row_shows_the_working_folder_name(tour_browser):  # noqa: F811
    _, evaluate = tour_browser
    result = evaluate('''(()=>{
      const agent=(name,extra={})=>({name,category:'agent',running:true,act_state:'wait',...extra});
      liveRosterAgents=[
        agent('CopperFixture',{cwd:'/home/fixture/Documents/orrery'}),
        agent('QuartzFixture',{cwd:'/home/fixture/orrery-telemetry/'}),
        agent('BeaconFixture'),
      ];
      renderRoster();
      const row=name=>{
        const repo=tiles.get(name).querySelector('.roster-repo');
        return {hidden:repo.hidden,text:repo.innerText.trim(),title:repo.title};
      };
      return [row('CopperFixture'),row('QuartzFixture'),row('BeaconFixture')];
    })()''')
    assert result[0] == dict(hidden=False, text='orrery', title='Working folder: /home/fixture/Documents/orrery')
    assert result[1]['text'] == 'orrery-telemetry' and not result[1]['hidden']
    assert result[2]['hidden'] and result[2]['text'] == ''
