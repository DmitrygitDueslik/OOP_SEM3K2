using System.Text;

Console.OutputEncoding = Encoding.UTF8;

var airline = new Airline("LOT");
var airplane = new Airplane("SP-LVA", 1);
var flight = new Flight("LO381", "Варшава", "Гданьск", new DateOnly(2026, 12, 15), airplane, airline);
var booking = new BookingSystem(new[] { flight });
var passenger = new Passenger("Анна Иванова");

foreach (var match in booking.SearchFlights("Варшава", "Гданьск", flight.Departure))
    Console.WriteLine($"Найден рейс {match.Number}: {match.Origin} — {match.Destination}, {match.Departure:dd.MM.yyyy} ({match.Airline.Name})");

var ticket = booking.BookTicket(passenger, flight.Number)
    ?? throw new InvalidOperationException("Ожидалось успешное бронирование.");
Console.WriteLine($"Билет №{ticket.Number}: {ticket.Passenger.Name}, рейс {ticket.Flight.Number}, место {ticket.Seat}.");

var extraTicket = booking.BookTicket(new Passenger("Иван Петров"), flight.Number);
if (extraTicket is not null)
    throw new InvalidOperationException("В самолёте не осталось свободных мест.");
Console.WriteLine("Повторное бронирование: свободных мест нет.");

record Airline(string Name);
record Airplane(string Registration, int SeatCount);
record Passenger(string Name);
record Ticket(int Number, Passenger Passenger, Flight Flight, int Seat);

internal class Flight(string number, string origin, string destination, DateOnly departure, Airplane airplane, Airline airline)
{
    private readonly List<Ticket> tickets = new();
    public string Number { get; } = number;
    public string Origin { get; } = origin;
    public string Destination { get; } = destination;
    public DateOnly Departure { get; } = departure;
    public Airplane Airplane { get; } = airplane;
    public Airline Airline { get; } = airline;

    public Ticket? ReserveSeat(Passenger passenger, int ticketNumber)
    {
        if (tickets.Count >= Airplane.SeatCount)
            return null;

        var ticket = new Ticket(ticketNumber, passenger, this, tickets.Count + 1);
        tickets.Add(ticket);
        return ticket;
    }
}

internal class BookingSystem(IEnumerable<Flight> flights)
{
    private readonly List<Flight> schedule = flights.ToList();
    private int lastTicketNumber;

    public IEnumerable<Flight> SearchFlights(string origin, string destination, DateOnly date) =>
        schedule.Where(flight =>
            string.Equals(flight.Origin, origin, StringComparison.OrdinalIgnoreCase) &&
            string.Equals(flight.Destination, destination, StringComparison.OrdinalIgnoreCase) &&
            flight.Departure == date);

    public Ticket? BookTicket(Passenger passenger, string flightNumber)
    {
        var flight = schedule.Find(item => item.Number == flightNumber);
        var ticket = flight?.ReserveSeat(passenger, lastTicketNumber + 1);
        if (ticket is not null)
            lastTicketNumber = ticket.Number;
        return ticket;
    }
}