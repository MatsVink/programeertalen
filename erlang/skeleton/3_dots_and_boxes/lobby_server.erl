%%%-------------------------------------------------------------------
%%% @author Mats Vink, Informatica bachelor, 15874648
%%% Lobby server module voor het dots-and-boxes spel.
%%% Deze module implementeert een gen_server die meerdere spelinstanties
%%% beheert. Het houdt bij welke spellen actief zijn, start nieuwe spellen
%%% en verwijdert beëindigde spellen uit de lijst.
%%%-------------------------------------------------------------------

-module(lobby_server).

-behaviour(gen_server).

-export([start/0, new_game/3, games/0]).

-export([init/1, handle_call/3, handle_cast/2, handle_info/2, terminate/2]).

% Start de lobby server
start() ->
    gen_server:start_link({local, ?MODULE}, ?MODULE, [], []).

% Start een nieuwe game met gegeven breedte, hoogte en spelers
new_game(Width, Height, Players) ->
    gen_server:call(?MODULE, {new_game, Width, Height, Players}).

% Haal de lijst van actieve games op
games() ->
    gen_server:call(?MODULE, games).


init([]) ->
    process_flag(trap_exit, true),
    {ok, []}.  % State is een lijst van game pids

handle_call({new_game, Width, Height, Players}, _From, Games) ->
    % Bepaal welke module te gebruiken (voor tests)
    Module = case code:is_loaded(mock_game_server) of
                 {file, _} -> mock_game_server;
                 false -> game_server
             end,

    % Start een nieuwe game_server en monitor deze
    {ok, GamePid} = Module:start_link({Width, Height, Players}),
    _Ref = erlang:monitor(process, GamePid),

    {reply, {ok, GamePid}, [GamePid | Games]};

handle_call(games, _From, Games) ->
    {reply, Games, Games}.

handle_cast(_Msg, State) ->
    {noreply, State}.

% Verwijder gestopte games uit de lijst
handle_info({'DOWN', _Ref, process, Pid, _Reason}, Games) ->
    NewGames = lists:delete(Pid, Games),
    {noreply, NewGames};

handle_info(_Info, State) ->
    {noreply, State}.

terminate(_Reason, _State) ->
    ok.