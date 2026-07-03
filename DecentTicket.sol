// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract DecentTicket {
    string public name = "DecentTicket NFT";
    string public symbol = "TICKET";
    
    address public owner;
    uint256 private _ticketIdCounter;

    struct Event {
        uint256 id;
        string name;
        uint256 price; // in Wei
        uint256 maxSupply;
        uint256 sold;
        string date;
        string venue;
        bool active;
    }

    struct Ticket {
        uint256 eventId;
        bool checkedIn;
        uint256 purchaseTime;
    }

    mapping(uint256 => Event) public events;
    uint256 public eventCount;

    // NFT mapping standard (simplified ERC-721 for visual clarity in educational simulation)
    mapping(uint256 => address) private _tokenOwner;
    mapping(address => uint256) private _balances;
    mapping(uint256 => Ticket) public tickets;

    // Events
    event EventCreated(uint256 indexed eventId, string name, uint256 price, uint256 maxSupply, string date, string venue);
    event TicketPurchased(address indexed buyer, uint256 indexed eventId, uint256 indexed tokenId, uint256 price);
    event TicketCheckedIn(uint256 indexed tokenId, address indexed holder);
    event EventStatusChanged(uint256 indexed eventId, bool active);
    event StockRefilled(uint256 indexed eventId, uint256 newMaxSupply);

    modifier onlyOwner() {
        require(msg.sender == owner, "Hanya Owner yang dapat melakukan ini");
        _;
    }

    constructor() {
        owner = msg.sender;
        
        // Pre-create some events for visual clarity in classes
        createEvent("Coldplay Music of the Spheres", 0.05 ether, 100, "Gelora Bung Karno Stadium", "2026-11-15");
        createEvent("Decentralized Tech Summit", 0.02 ether, 50, "Jakarta Convention Center", "2026-12-05");
        createEvent("Block & Roll Music Festival", 0.01 ether, 200, "Ancol Carnival Beach", "2026-08-20");
    }

    function createEvent(
        string memory _name,
        uint256 _price,
        uint256 _maxSupply,
        string memory _venue,
        string memory _date
    ) public onlyOwner {
        eventCount++;
        events[eventCount] = Event({
            id: eventCount,
            name: _name,
            price: _price,
            maxSupply: _maxSupply,
            sold: 0,
            date: _date,
            venue: _venue,
            active: true
        });
        emit EventCreated(eventCount, _name, _price, _maxSupply, _date, _venue);
    }

    function buyTicket(uint256 _eventId) public payable {
        Event storage myEvent = events[_eventId];
        require(myEvent.active, "Event tidak aktif");
        require(myEvent.sold < myEvent.maxSupply, "Tiket sudah habis terjual");
        require(msg.value >= myEvent.price, "Saldo ETH tidak mencukupi harga tiket");

        myEvent.sold++;
        _ticketIdCounter++;
        uint256 newTicketId = _ticketIdCounter;

        _tokenOwner[newTicketId] = msg.sender;
        _balances[msg.sender]++;

        tickets[newTicketId] = Ticket({
            eventId: _eventId,
            checkedIn: false,
            purchaseTime: block.timestamp
        });

        emit TicketPurchased(msg.sender, _eventId, newTicketId, myEvent.price);

        // Refund excess payment
        if (msg.value > myEvent.price) {
            payable(msg.sender).transfer(msg.value - myEvent.price);
        }
    }

    function checkInTicket(uint256 _tokenId) public {
        require(_tokenOwner[_tokenId] == msg.sender, "Anda bukan pemilik tiket ini");
        require(!tickets[_tokenId].checkedIn, "Tiket sudah di-check-in sebelumnya");

        tickets[_tokenId].checkedIn = true;

        emit TicketCheckedIn(_tokenId, msg.sender);
    }

    function setEventStatus(uint256 _eventId, bool _active) public onlyOwner {
        events[_eventId].active = _active;
        emit EventStatusChanged(_eventId, _active);
    }

    function refillStock(uint256 _eventId, uint256 _amount) public onlyOwner {
        events[_eventId].maxSupply += _amount;
        emit StockRefilled(_eventId, events[_eventId].maxSupply);
    }

    function withdraw() public onlyOwner {
        uint256 balance = address(this).balance;
        require(balance > 0, "Tidak ada saldo untuk ditarik");
        payable(owner).transfer(balance);
    }

    // ERC-721 standard read functions for compatibility/education
    function ownerOf(uint256 _tokenId) public view returns (address) {
        address tokenOwnerAddr = _tokenOwner[_tokenId];
        require(tokenOwnerAddr != address(0), "ERC721: owner query untuk token yang tidak ada");
        return tokenOwnerAddr;
    }

    function balanceOf(address _owner) public view returns (uint256) {
        require(_owner != address(0), "ERC721: balance query untuk alamat nol");
        return _balances[_owner];
    }
}
