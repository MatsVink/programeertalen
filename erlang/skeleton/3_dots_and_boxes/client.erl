%%%-------------------------------------------------------------------
%%% @author Mats Vink, Informatica, 15874648
%%% Client module voor het dots-and-boxes spel.
%%% Deze module implementeert een client die kan communiceren met de
%%% game_server. De client kan zetten doen en reageren op berichten
%%% van de server.
%%%
%%%-------------------------------------------------------------------

-module(client).
-export([move/0, new/0, choose_random_wall/1]).

% Start de client en ga naar de main loop.
move() ->
    io:format("Client starting~n"),
    seed_random_generator(),
    client_loop().

% Seed de random number generator.
seed_random_generator() ->
    <<S1:32, S2:32, S3:32>> = crypto:strong_rand_bytes(12),
    rand:seed(exs1024, {S1, S2, S3}).

% Client main loop om berichten te ontvangen en te verwerken.
client_loop() ->
    receive
        finished ->
            handle_finished();
        {move, ServerPid, Grid} ->
            handle_move_message(ServerPid, Grid);
        _ ->
            handle_unexpected_message()
    after 5000 ->
        handle_timeout()
    end.

% Handle het 'finished' bericht.
handle_finished() ->
    io:format("~p: I am done~n", [self()]).

% Handle het 'move' bericht van de server.
handle_move_message(ServerPid, Grid) ->
    io:format("Client received move command, sending move to ~p~n",
              [ServerPid]),
    Wall = choose_random_wall(Grid),
    io:format("Chosen Wall: ~p~n", [Wall]),
    gen_server:call(ServerPid, {move, Wall}),
    client_loop().

% Handle een timeout.
handle_timeout() ->
    io:format("Client timed out waiting for messages~n"),
    client_loop().

% Handle een onverwacht bericht.
handle_unexpected_message() ->
    io:format("Client received an unexpected message~n"), % Log onverwacht bericht
    client_loop().

% Start een nieuw client proces.
new() ->
    spawn(client, move, []).

% Kies een willekeurige muur van het grid.
choose_random_wall(Grid) ->
    OpenSpots = grid:get_open_spots(Grid),
    case OpenSpots of
        [] ->
            []; % Geen open muren meer
        _ ->
            Index = rand:uniform(length(OpenSpots)),
            lists:nth(Index, OpenSpots)
    end.
