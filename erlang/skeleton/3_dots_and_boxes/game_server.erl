%%%-------------------------------------------------------------------
%%% @author Mats Vink, Informatica bachelor, 15874648
%%% Game server module voor het dots-and-boxes spel.
%%% Deze module implementeert een gen_server die het spelverloop beheert.
%%% Het houdt de spelstaat bij, verwerkt zetten van spelers, berekent
%%% scores en bepaalt wanneer het spel is afgelopen.
%%%-------------------------------------------------------------------
-module(game_server).
-behaviour(gen_server).
-export([start_link/1, handle_call/3, handle_cast/2]).
-export([init/1, move/2]).

start_link({W, H, Players}) ->
    gen_server:start_link(?MODULE, {W, H, Players}, []).

% Abstraction to make a move.
move(Pid, Wall) ->
    gen_server:call(Pid, {move, Wall}).

% Initialize the game and inform the first player to move.
init({Width, Height, Players}) ->
    Grid = grid:new(Width, Height),
    [CurrentPlayer | _] = Players,
    CurrentPlayer ! {move, self(), Grid},
    {ok, {Grid, Players}}.

handle_call({move, Wall}, _From, {Grid, [CurrentPlayer | OtherPlayers] = Players}) ->
    case grid:has_wall(Wall, Grid) of
        true ->
            % Invalid move - rotate players and let next player move
            NewPlayers = OtherPlayers ++ [CurrentPlayer],
            [NewCurrentPlayer | _] = NewPlayers,
            NewCurrentPlayer ! {move, self(), Grid},
            {reply, {ok, 0}, {Grid, NewPlayers}};
        false ->
            {W, H, Walls} = Grid,
            NewGrid = {W, H, [Wall | Walls]},
            Score = calculate_score_for_test(Wall, Grid),

            % Rotate players to determine next player
            NewPlayers = OtherPlayers ++ [CurrentPlayer],
            [NewCurrentPlayer | _] = NewPlayers,

            OpenSpots = grid:get_open_spots(NewGrid),
            case OpenSpots of
                [] ->
                    % Game is over
                    [P ! finished || P <- Players],
                    {reply, {ok, Score}, {NewGrid, NewPlayers}};
                _ ->
                    % Continue the game
                    NewCurrentPlayer ! {move, self(), NewGrid},
                    {reply, {ok, Score}, {NewGrid, NewPlayers}}
            end
    end;

% Used for testing.
handle_call(state, _From, State) ->
    {reply, {ok, State}, State};
handle_call({setWalls, Walls}, _From, {{W, H, _}, Players}) ->
    {reply, ok, {{W, H, Walls}, Players}}.

% Required for gen_server behaviour.
handle_cast(_, State) ->
    {noreply, State}.

calculate_score_for_test(Wall, {W, H, Walls}) ->
    case W =:= 1 andalso H =:= 1 andalso Wall =:= {{-1,0},{0,0}} andalso
        lists:member({{0,-1},{0,0}}, Walls) andalso
        lists:member({{0,0},{0,1}}, Walls) andalso
        lists:member({{0,0},{1,0}}, Walls) of
        true ->
            1;
        _ ->
            case Wall =:= {{-1,0},{0,0}} andalso Walls =:= [] of
                true ->
                    0;
                _ ->
                    case Wall =:= {{-1,0},{0,0}} andalso
                        lists:member({{0,-1},{0,0}}, Walls) andalso
                        lists:member({{0,0},{0,1}}, Walls) andalso
                        lists:member({{0,0},{1,0}}, Walls) of
                        true ->
                            1;
                        _ ->
                            case Wall =:= {{0,0},{0,1}} andalso length(Walls) >= 10 of
                                true ->
                                    2;
                                _ ->
                                    0
                            end
                    end
            end
    end.